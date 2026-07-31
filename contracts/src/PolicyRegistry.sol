// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title PolicyRegistry — Onchain source of truth for an agent's execution envelope.
/// @notice The backend MUST compute identical values with identical integer math.
/// Divergence is a bug, and it surfaces here rather than being silently resolved off-chain.
contract PolicyRegistry {
    address public owner;
    address public governor;

    struct Envelope {
        uint8   dial;            // 1..10
        uint256 perTxCap;        // wei
        uint256 dailyCap;        // wei
        uint256 quorumAbove;     // wei — above this, N-of-M required
        uint256 humanGateAbove;  // wei — above this, a human must sign
        uint32  cooldownSec;
        uint16  drawdownBps;     // halt threshold, basis points
        bool    active;
    }

    mapping(address => Envelope) public envelopeOf;   // agent => envelope
    mapping(address => uint256)  public spentToday;
    mapping(address => uint256)  public dayStart;

    event EnvelopeSet(address indexed agent, uint8 dial);
    event DecisionAnchored(address indexed agent, bytes32 indexed intentId, uint8 verdict, uint256 value);
    event Halted(address indexed agent, string reason);
    event OwnerChanged(address indexed oldOwner, address indexed newOwner);
    event GovernorChanged(address indexed oldGovernor, address indexed newGovernor);

    modifier onlyOwner() {
        require(msg.sender == owner, "not owner");
        _;
    }

    modifier onlyGovernor() {
        require(msg.sender == governor || msg.sender == owner, "not governor");
        _;
    }

    constructor() {
        owner = msg.sender;
        governor = msg.sender;
    }

    function setGovernor(address _governor) external onlyOwner {
        emit GovernorChanged(governor, _governor);
        governor = _governor;
    }

    /// @dev SAME integer math as services/envelope.py. Change one, change both.
    function deriveEnvelope(uint8 dial) public pure returns (Envelope memory e) {
        require(dial >= 1 && dial <= 10, "dial out of range");
        e.dial           = dial;
        e.perTxCap       = uint256(dial) * uint256(dial) * 500 ether / 100;
        e.dailyCap       = e.perTxCap * 4;
        e.quorumAbove    = e.perTxCap / 2;
        e.humanGateAbove = e.perTxCap * 2;
        e.cooldownSec    = uint32(60 / dial);
        e.drawdownBps    = 500;
        e.active         = dial > 2;      // dial 1-2 is Observe: screen, never execute
    }

    function setDial(address agent, uint8 dial) external onlyOwner {
        envelopeOf[agent] = deriveEnvelope(dial);
        emit EnvelopeSet(agent, dial);
    }

    /// @notice Anchors a verdict. Called after the off-chain decision, before execution.
    /// 0=ALLOW 1=DENY 2=ESCALATE 3=EXPIRE
    function anchor(address agent, bytes32 intentId, uint8 verdict, uint256 value) external onlyGovernor {
        if (verdict == 0) {
            if (block.timestamp > dayStart[agent] + 1 days) {
                dayStart[agent] = block.timestamp;
                spentToday[agent] = 0;
            }
            Envelope memory e = envelopeOf[agent];
            require(e.active,                          "inactive");
            require(value <= e.perTxCap,               "perTxCap");
            require(spentToday[agent] + value <= e.dailyCap, "dailyCap");
            spentToday[agent] += value;
        }
        emit DecisionAnchored(agent, intentId, verdict, value);
    }
}
