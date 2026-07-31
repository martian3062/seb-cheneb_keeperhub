// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title AgentRegistry — Onchain registry of authorized agents and their identity public keys.
contract AgentRegistry {
    address public owner;

    struct AgentInfo {
        address agentAddress;
        string  name;
        bytes   pubkey;
        uint8   dial;
        bool    active;
        uint256 registeredAt;
    }

    mapping(address => AgentInfo) public agents;
    address[] public agentList;

    event AgentRegistered(address indexed agentAddress, string name, uint8 dial);
    event AgentStatusChanged(address indexed agentAddress, bool active);
    event AgentDialUpdated(address indexed agentAddress, uint8 dial);

    modifier onlyOwner() {
        require(msg.sender == owner, "not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function registerAgent(address agentAddress, string calldata name, bytes calldata pubkey, uint8 dial) external onlyOwner {
        require(agentAddress != address(0), "zero address");
        require(dial >= 1 && dial <= 10, "dial out of range");

        if (agents[agentAddress].agentAddress == address(0)) {
            agentList.push(agentAddress);
        }

        agents[agentAddress] = AgentInfo({
            agentAddress: agentAddress,
            name: name,
            pubkey: pubkey,
            dial: dial,
            active: true,
            registeredAt: block.timestamp
        });

        emit AgentRegistered(agentAddress, name, dial);
    }

    function setAgentStatus(address agentAddress, bool active) external onlyOwner {
        require(agents[agentAddress].agentAddress != address(0), "agent not found");
        agents[agentAddress].active = active;
        emit AgentStatusChanged(agentAddress, active);
    }

    function setAgentDial(address agentAddress, uint8 dial) external onlyOwner {
        require(agents[agentAddress].agentAddress != address(0), "agent not found");
        require(dial >= 1 && dial <= 10, "dial out of range");
        agents[agentAddress].dial = dial;
        emit AgentDialUpdated(agentAddress, dial);
    }

    function getAgentCount() external view returns (uint256) {
        return agentList.length;
    }
}
