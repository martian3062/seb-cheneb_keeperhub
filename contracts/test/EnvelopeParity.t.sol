// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import "../src/PolicyRegistry.sol";

contract EnvelopeParityTest is Test {
    PolicyRegistry public registry;

    function setUp() public {
        registry = new PolicyRegistry();
    }

    function test_deriveEnvelope_AllDials() public view {
        // Dial 1 (Observe mode, active = false)
        PolicyRegistry.Envelope memory e1 = registry.deriveEnvelope(1);
        assertEq(e1.dial, 1);
        assertEq(e1.perTxCap, 1 * 1 * 500 ether / 100); // 5 ether
        assertEq(e1.dailyCap, e1.perTxCap * 4);          // 20 ether
        assertEq(e1.quorumAbove, e1.perTxCap / 2);      // 2.5 ether
        assertEq(e1.humanGateAbove, e1.perTxCap * 2);   // 10 ether
        assertEq(e1.cooldownSec, 60);
        assertEq(e1.drawdownBps, 500);
        assertFalse(e1.active);

        // Dial 2 (Observe mode, active = false)
        PolicyRegistry.Envelope memory e2 = registry.deriveEnvelope(2);
        assertEq(e2.perTxCap, 4 * 500 ether / 100); // 20 ether
        assertFalse(e2.active);

        // Dial 5 (Balanced mode, active = true)
        PolicyRegistry.Envelope memory e5 = registry.deriveEnvelope(5);
        assertEq(e5.dial, 5);
        assertEq(e5.perTxCap, 25 * 500 ether / 100); // 125 ether
        assertEq(e5.dailyCap, 500 ether);
        assertEq(e5.cooldownSec, 12);
        assertTrue(e5.active);

        // Dial 10 (Autonomous mode, active = true)
        PolicyRegistry.Envelope memory e10 = registry.deriveEnvelope(10);
        assertEq(e10.dial, 10);
        assertEq(e10.perTxCap, 100 * 500 ether / 100); // 500 ether
        assertEq(e10.dailyCap, 2000 ether);
        assertEq(e10.cooldownSec, 6);
        assertTrue(e10.active);
    }

    function test_anchor_verdicts() public {
        address agent = address(0x123);
        registry.setDial(agent, 5);

        bytes32 intentId = keccak256("intent_001");
        // Verdict ALLOW = 0
        registry.anchor(agent, intentId, 0, 10 ether);

        assertEq(registry.spentToday(agent), 10 ether);
    }

    function test_anchor_rejection_over_cap() public {
        address agent = address(0x456);
        registry.setDial(agent, 3); // Dial 3 perTxCap = 9 * 5 = 45 ether

        bytes32 intentId = keccak256("intent_over_cap");
        vm.expectRevert("perTxCap");
        registry.anchor(agent, intentId, 0, 50 ether);
    }
}
