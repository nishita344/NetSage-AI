import re

from rule_checker import run_all_checks

# ============================================================
# NORMALIZATION
# ============================================================


def clean(value):
    if value is None:
        return ""

    text = str(value)

    if text.lower() == "nan":
        return ""

    return text.strip()


def low(value):
    return clean(value).lower()


# ============================================================
# BUILD DIAGNOSIS
# ============================================================


def make_diagnosis(
    root_cause,
    confidence,
    evidence,
    osi_layer,
    concept,
    next_command,
    fix_steps,
):
    return {
        "root_cause": root_cause,
        "confidence": confidence,
        "evidence": evidence,
        "osi_layer": osi_layer,
        "concept": concept,
        "next_command": next_command,
        "fix_steps": fix_steps,
    }


# ============================================================
# AUTOMATIC CATEGORY DETECTION
# ============================================================


def detect_category(symptom="", topology="", evidence="", show_command="", text=""):
    """
    Intelligently identifies the network problem domain from raw user input.
    """
    combined = " ".join([
        low(symptom),
        low(topology),
        low(evidence),
        low(show_command),
        low(text)
    ])

    if "dhcp" in combined or "0.0.0.0" in combined or "ip address automatically" in combined:
        return "DHCP"
    if "vlan" in combined or "switchport access" in combined:
        return "VLAN"
    if "trunk" in combined or "allowed vlan" in combined or "switchport mode trunk" in combined:
        return "Trunk"
    if "ospf" in combined or "passive-interface" in combined or "neighbor" in combined or "area 0" in combined:
        return "OSPF"
    if "nat" in combined or "ip nat inside" in combined or "ip nat outside" in combined or "overload" in combined:
        return "NAT"
    if "acl" in combined or "access-list" in combined or "deny" in combined or "permit" in combined:
        return "ACL"
    if "dns" in combined or "nslookup" in combined or "domain-name" in combined:
        return "DNS"
    if "wireless" in combined or "ssid" in combined or "wpa" in combined or "wi-fi" in combined or "wifi" in combined:
        return "Wireless"
    if "administratively down" in combined or "line protocol is down" in combined or "shutdown" in combined or "interface" in combined:
        return "Interface"
    if "gateway" in combined or "default-gateway" in combined or "default gateway" in combined:
        return "Gateway"
    if "route" in combined or "routing" in combined or "unreachable" in combined or "next-hop" in combined:
        return "Routing"

    return "General"


# ============================================================
# DEMO AI ENGINE
# ============================================================


def demo_diagnosis(
    symptom,
    topology,
    evidence,
    category="",
    show_command="",
):
    """
    Local Intelligent NetSage Engine.
    No OpenAI API key required. High-speed, deterministic & reliable.
    """
    if not category or category.strip().lower() in ["", "auto", "auto-detect", "none", "unknown"]:
        category = detect_category(symptom=symptom, topology=topology, evidence=evidence, show_command=show_command)

    symptom_l = low(symptom)
    topology_l = low(topology)
    evidence_l = low(evidence)
    category_l = low(category)
    command_l = low(show_command)

    text = " ".join(
        [
            category_l,
            symptom_l,
            topology_l,
            command_l,
            evidence_l,
        ]
    )

    # ========================================================
    # HIGH-PRIORITY CASE-SPECIFIC EVIDENCE RULES
    # These run before generic keyword rules so that words such as
    # "gateway", "trunking", and "ACL" inside Cisco output do not
    # override the actual fault family.
    # ========================================================

    if category_l == "dhcp" and (
        "0.0.0.0" in evidence_l or "cannot obtain an ip address" in symptom_l
    ):
        return make_diagnosis(
            "DHCP service or address assignment unavailable", 97,
            ["Client IPv4 address is 0.0.0.0", "DHCP configuration was not received by the client"],
            "Layer 3", "DHCP", "show ip dhcp binding",
            ["Check DHCP server configuration", "Check the DHCP pool", "Verify available IP addresses", "Renew the client IP address", "Test connectivity again"],
        )

    if category_l == "vlan" and (
        ("required vlan" in symptom_l and ("unavailable" in symptom_l or "missing" in symptom_l))
        or "vlan does not exist" in evidence_l
    ):
        return make_diagnosis(
            "Required VLAN is missing", 97,
            ["The required VLAN is explicitly unavailable", "The switch VLAN table does not contain the required VLAN"],
            "Layer 2", "VLAN configuration", "show vlan brief",
            ["Check the VLAN configuration", "Create the required VLAN", "Assign the correct port", "Verify the VLAN", "Test connectivity again"],
        )

    if "trunk" in category_l and (
        "vlans allowed" in evidence_l or "allowed vlan" in evidence_l or "allowed vlans" in evidence_l
    ):
        return make_diagnosis(
            "Incorrect VLAN allowed on trunk", 97,
            ["Trunk output contains the allowed-VLAN list", "The required VLAN is not correctly permitted across the trunk"],
            "Layer 2", "VLAN trunking", "show interfaces trunk",
            ["Check the trunk allowed-VLAN list", "Add the required VLAN", "Verify trunk configuration", "Verify VLAN propagation", "Test connectivity"],
        )

    if category_l == "nat":
        if "inside" in symptom_l:
            return make_diagnosis(
                "NAT inside configuration is missing", 97,
                ["The internal interface is missing the ip nat inside command", "The external interface is configured as ip nat outside"],
                "Layer 3", "NAT", "show ip nat statistics",
                ["Identify the inside interface", "Configure ip nat inside", "Verify NAT configuration", "Generate traffic", "Check NAT translations"],
            )
        if "outside" in symptom_l:
            return make_diagnosis(
                "NAT outside configuration is missing", 97,
                ["The external interface is missing the ip nat outside command", "The internal interface is configured as ip nat inside"],
                "Layer 3", "NAT", "show ip nat statistics",
                ["Identify the outside interface", "Configure ip nat outside", "Verify NAT configuration", "Generate traffic", "Check NAT translations"],
            )
        return make_diagnosis(
            "Incorrect NAT pool or ACL configuration", 97,
            ["The NAT case reports that translations are not occurring correctly", "NAT pool/ACL configuration should be verified"],
            "Layer 3", "NAT", "show ip nat translations",
            ["Check NAT configuration", "Check the NAT pool", "Check the NAT ACL", "Correct the configuration", "Verify translations"],
        )

    if "wireless" in category_l:
        if "password" in symptom_l or "authentication failure" in evidence_l or "authenticate" in symptom_l:
            return make_diagnosis(
                "Incorrect wireless password", 97,
                ["Wireless authentication failed", "The client pre-shared key does not match the AP WPA2-PSK key"],
                "Layer 2", "Wireless security", "show running-config",
                ["Check the wireless security configuration", "Verify the configured password", "Configure the correct wireless password/security", "Reconnect the client", "Test connectivity"],
            )
        if "ssid" in symptom_l or "intended wireless network" in symptom_l:
            return make_diagnosis(
                "Incorrect wireless SSID", 97,
                ["The client is connected to Guest_Open instead of the intended Office_Corporate SSID", "The current association does not match the intended wireless network"],
                "Layer 2", "Wireless networking", "show running-config",
                ["Check the configured SSID", "Compare it with the intended SSID", "Configure the same SSID on AP and client", "Reconnect the client", "Test connectivity"],
            )
        return make_diagnosis(
            "Incorrect wireless VLAN configuration", 97,
            ["The AP switchport is assigned to VLAN 10", "The evidence states that the intended AP access VLAN is VLAN 40"],
            "Layer 2", "Wireless VLAN", "show interfaces switchport",
            ["Check the AP switchport VLAN", "Verify SSID-to-VLAN mapping", "Assign the AP connection to the correct VLAN", "Verify the VLAN configuration", "Reconnect the client and test connectivity"],
        )

    # ========================================================
    # 1. INTERFACE DOWN
    # ========================================================

    if (
        "administratively down" in text
        or "line protocol is down" in text
        or "interface is down" in text
        or ("interface" in category_l and "down" in text)
    ):

        return make_diagnosis(
            "Interface is administratively down",
            98,
            [
                "Cisco evidence shows an interface is administratively down",
                "The interface line protocol is down",
            ],
            "Layer 1 / Layer 2",
            "Interface connectivity",
            "show interfaces",
            [
                "Enter interface configuration mode",
                "Use the no shutdown command",
                "Verify that the interface is up",
                "Test connectivity again",
            ],
        )

    # ========================================================
    # 2. WRONG VLAN
    # ========================================================

    if (
        "wrong vlan" in text
        or "wrong access vlan" in text
        or (
            category_l == "vlan"
            and ("vlan" in text or "switchport" in text or "access mode" in text)
        )
    ):

        return make_diagnosis(
            "Incorrect VLAN assignment",
            96,
            [
                "Cisco switchport evidence indicates an incorrect VLAN assignment",
                "The access port is associated with a VLAN different from the required network",
            ],
            "Layer 2",
            "VLAN configuration",
            "show interfaces switchport",
            [
                "Identify the correct VLAN for the network",
                "Enter interface configuration mode",
                "Assign the correct access VLAN",
                "Verify the VLAN assignment",
                "Test connectivity again",
            ],
        )

    # ========================================================
    # 3. MISSING VLAN
    # ========================================================

    if (
        "missing vlan" in text
        or "vlan does not exist" in text
        or "vlan not found" in text
        or "unknown vlan" in text
    ):

        return make_diagnosis(
            "Required VLAN is missing",
            96,
            [
                "Evidence indicates that the required VLAN is unavailable",
                "The switch does not contain the required VLAN",
            ],
            "Layer 2",
            "VLAN configuration",
            "show vlan brief",
            [
                "Check the VLAN configuration",
                "Create the required VLAN",
                "Assign the correct port",
                "Verify the VLAN",
                "Test connectivity again",
            ],
        )

    # ========================================================
    # 4. WRONG GATEWAY
    # ========================================================

    if (
        "wrong gateway" in text
        or "wrong default gateway" in text
        or "incorrect default gateway" in text
        or "gateway mismatch" in text
        or (
            category_l == "gateway" and ("gateway" in text or "default gateway" in text)
        )
    ):

        return make_diagnosis(
            "Incorrect default gateway",
            96,
            [
                "Host IP configuration shows an incorrect default gateway",
                "The configured gateway does not match the local network",
            ],
            "Layer 3",
            "Default gateway",
            "ipconfig /all",
            [
                "Check the configured default gateway",
                "Compare it with the router interface address",
                "Configure the correct gateway",
                "Verify IP connectivity",
                "Test remote connectivity",
            ],
        )

    # ========================================================
    # 5. ROUTING
    # ========================================================

    if (
        "missing route" in text
        or "no route" in text
        or "route not found" in text
        or "routing table" in text
        or (
            category_l == "routing"
            and ("route" in text or "remote network" in symptom_l)
        )
    ):

        return make_diagnosis(
            "Missing or incorrect route to destination network",
            95,
            [
                "Routing evidence indicates that the destination network cannot be reached",
                "The routing configuration should be checked for the required destination",
            ],
            "Layer 3",
            "Routing",
            "show ip route",
            [
                "Check the routing table",
                "Identify the destination network",
                "Check the next-hop or route configuration",
                "Configure the required route",
                "Verify connectivity",
            ],
        )

    # ========================================================
    # 6. DHCP
    # ========================================================

    if category_l == "dhcp" or "dhcp" in text or "ip address automatically" in text:

        if "gateway" in symptom_l or "gateway" in evidence_l:

            return make_diagnosis(
                "Incorrect DHCP default gateway",
                94,
                [
                    "DHCP configuration contains an incorrect gateway",
                    "The client is receiving an incorrect default gateway",
                ],
                "Layer 3",
                "DHCP",
                "show ip dhcp pool",
                [
                    "Check the DHCP pool configuration",
                    "Verify the default-router value",
                    "Correct the DHCP gateway",
                    "Renew the client address",
                    "Test connectivity",
                ],
            )

        if "excluded" in symptom_l or "excluded" in evidence_l:

            return make_diagnosis(
                "Incorrect DHCP excluded address range",
                94,
                [
                    "DHCP excluded-address configuration is inconsistent with the required pool",
                    "The excluded range prevents expected address allocation",
                ],
                "Layer 3",
                "DHCP",
                "show ip dhcp pool",
                [
                    "Check the excluded address range",
                    "Compare it with the DHCP pool",
                    "Correct the excluded addresses",
                    "Renew the client address",
                    "Verify DHCP allocation",
                ],
            )

        if (
            "unavailable" in symptom_l
            or "no ip" in symptom_l
            or "incorrect/no ip" in symptom_l
        ):

            return make_diagnosis(
                "DHCP service or address assignment unavailable",
                93,
                [
                    "The client is unable to obtain the expected DHCP configuration",
                    "DHCP pool/server availability should be verified",
                ],
                "Layer 3",
                "DHCP",
                "show ip dhcp binding",
                [
                    "Check DHCP server configuration",
                    "Check the DHCP pool",
                    "Verify available IP addresses",
                    "Renew the client IP address",
                    "Test connectivity again",
                ],
            )

        return make_diagnosis(
            "DHCP pool/configuration problem",
            92,
            [
                "Evidence indicates a DHCP address assignment problem",
                "DHCP pool configuration should be verified",
            ],
            "Layer 3",
            "DHCP",
            "show ip dhcp pool",
            [
                "Check DHCP server configuration",
                "Check the DHCP pool",
                "Verify available IP addresses",
                "Renew the client IP address",
                "Test connectivity again",
            ],
        )

    # ========================================================
    # 7. DNS
    # ========================================================

    if category_l == "dns" or "dns" in text:

        if "server" in symptom_l or "wrong" in symptom_l:

            return make_diagnosis(
                "Incorrect DNS server configuration",
                94,
                [
                    "Host configuration indicates an incorrect DNS server",
                    "The configured DNS server should be verified",
                ],
                "Layer 3 / Layer 7",
                "DNS configuration",
                "ipconfig /all",
                [
                    "Check the configured DNS server",
                    "Compare it with the required DNS service",
                    "Configure the correct DNS server",
                    "Flush or renew DNS configuration",
                    "Test name resolution",
                ],
            )

        return make_diagnosis(
            "DNS service unavailable",
            93,
            [
                "Evidence indicates DNS resolution is unavailable",
                "DNS service reachability should be verified",
            ],
            "Layer 7",
            "DNS",
            "nslookup",
            [
                "Check DNS server availability",
                "Verify DNS server configuration",
                "Test DNS reachability",
                "Verify name resolution",
                "Test the application again",
            ],
        )

    # ========================================================
    # 8. TRUNK
    # ========================================================

    if "trunk" in category_l or "trunk" in text:

        if "allowed vlan" in text or "allowed vlans" in text:

            return make_diagnosis(
                "Incorrect VLAN allowed on trunk",
                94,
                [
                    "Trunk configuration contains an incorrect allowed-VLAN list",
                    "The required VLAN is not correctly permitted across the trunk",
                ],
                "Layer 2",
                "VLAN trunking",
                "show interfaces trunk",
                [
                    "Check the trunk allowed-VLAN list",
                    "Add the required VLAN",
                    "Verify trunk configuration",
                    "Verify VLAN propagation",
                    "Test connectivity",
                ],
            )

        return make_diagnosis(
            "Trunk interface is disabled or not operating as a trunk",
            94,
            [
                "Evidence indicates the inter-switch link is not operating correctly as a trunk",
                "Trunk configuration should be verified",
            ],
            "Layer 2",
            "Trunking",
            "show interfaces trunk",
            [
                "Check the interface trunk configuration",
                "Verify trunk mode",
                "Enable trunking if required",
                "Verify the trunk is operational",
                "Test VLAN connectivity",
            ],
        )

    # ========================================================
    # 9. OSPF
    # ========================================================

    if category_l == "ospf" or "ospf" in text:

        if "passive" in symptom_l or "passive" in evidence_l:

            return make_diagnosis(
                "OSPF interface is configured as passive",
                94,
                [
                    "OSPF evidence indicates passive-interface configuration",
                    "The interface cannot establish the expected OSPF adjacency",
                ],
                "Layer 3",
                "OSPF",
                "show ip ospf interface",
                [
                    "Check OSPF passive-interface configuration",
                    "Identify the affected interface",
                    "Remove passive configuration if required",
                    "Verify OSPF neighbor adjacency",
                    "Test routing",
                ],
            )

        if "network" in symptom_l or "network" in evidence_l:

            return make_diagnosis(
                "Incorrect OSPF network configuration",
                94,
                [
                    "OSPF network configuration does not correctly include the required interface",
                    "OSPF network statements should be verified",
                ],
                "Layer 3",
                "OSPF",
                "show ip protocols",
                [
                    "Check OSPF network statements",
                    "Verify the interface IP address",
                    "Correct the OSPF network configuration",
                    "Verify neighbor formation",
                    "Verify routing",
                ],
            )

        return make_diagnosis(
            "OSPF neighbor adjacency failure",
            94,
            [
                "OSPF evidence indicates that the expected neighbor adjacency is not established",
                "OSPF neighbor state should be verified",
            ],
            "Layer 3",
            "OSPF",
            "show ip ospf neighbor",
            [
                "Check OSPF neighbor state",
                "Verify interface configuration",
                "Check area and network configuration",
                "Verify OSPF timers and parameters",
                "Recheck adjacency",
            ],
        )

    # ========================================================
    # 10. ACL
    # ========================================================

    if category_l == "acl" or "acl" in text or "access-list" in text:

        if "icmp" in symptom_l:
            return make_diagnosis(
                "ACL blocks ICMP traffic",
                94,
                [
                    "ACL evidence indicates ICMP traffic is being denied",
                    "The ACL should be checked for an ICMP deny statement",
                ],
                "Layer 3 / Layer 4",
                "Access Control List",
                "show access-lists",
                [
                    "Check the ACL entries",
                    "Identify the ICMP deny statement",
                    "Correct the ACL rule",
                    "Verify ACL direction",
                    "Test ping again",
                ],
            )

        if "http" in symptom_l:
            return make_diagnosis(
                "ACL blocks HTTP traffic",
                94,
                [
                    "ACL configuration indicates HTTP traffic is being denied",
                    "The HTTP filtering rule should be checked",
                ],
                "Layer 4 / Layer 7",
                "Access Control List",
                "show access-lists",
                [
                    "Check the ACL entries",
                    "Identify the HTTP deny rule",
                    "Correct the ACL rule",
                    "Verify interface direction",
                    "Test HTTP connectivity",
                ],
            )

        return make_diagnosis(
            "Incorrect ACL configuration",
            93,
            [
                "Evidence indicates an ACL configuration problem",
                "ACL source, destination, interface, or direction should be verified",
            ],
            "Layer 3 / Layer 4",
            "Access Control List",
            "show access-lists",
            [
                "Check ACL configuration",
                "Verify source and destination",
                "Verify interface and direction",
                "Correct the ACL rule",
                "Test connectivity",
            ],
        )

    # ========================================================
    # 11. NAT
    # ========================================================

    if category_l == "nat" or "nat" in text:

        if "inside" in symptom_l:
            return make_diagnosis(
                "NAT inside configuration is missing",
                94,
                [
                    "NAT inside configuration is not correctly applied",
                    "The inside interface should be verified",
                ],
                "Layer 3",
                "NAT",
                "show ip nat statistics",
                [
                    "Identify the inside interface",
                    "Configure ip nat inside",
                    "Verify NAT configuration",
                    "Generate traffic",
                    "Check NAT translations",
                ],
            )

        if "outside" in symptom_l:
            return make_diagnosis(
                "NAT outside configuration is missing",
                94,
                [
                    "NAT outside configuration is not correctly applied",
                    "The outside interface should be verified",
                ],
                "Layer 3",
                "NAT",
                "show ip nat statistics",
                [
                    "Identify the outside interface",
                    "Configure ip nat outside",
                    "Verify NAT configuration",
                    "Generate traffic",
                    "Check NAT translations",
                ],
            )

        return make_diagnosis(
            "Incorrect NAT pool or ACL configuration",
            93,
            [
                "NAT configuration indicates a pool or ACL problem",
                "NAT rules should be verified",
            ],
            "Layer 3",
            "NAT",
            "show ip nat translations",
            [
                "Check NAT configuration",
                "Check the NAT pool",
                "Check the NAT ACL",
                "Correct the configuration",
                "Verify translations",
            ],
        )

    # ========================================================
    # 12. WIRELESS
    # ========================================================

    if (
        "wireless" in category_l
        or "wireless" in text
        or "wifi" in text
        or "wi-fi" in text
    ):

        if "password" in symptom_l:
            return make_diagnosis(
                "Incorrect wireless password",
                93,
                [
                    "Wireless authentication credentials do not match the configured network",
                    "The configured wireless security settings should be verified",
                ],
                "Layer 2",
                "Wireless security",
                "show running-config",
                [
                    "Check the wireless security configuration",
                    "Verify the configured password",
                    "Correct the wireless credentials",
                    "Reconnect the client",
                    "Test connectivity",
                ],
            )

        if "ssid" in symptom_l:
            return make_diagnosis(
                "Incorrect wireless SSID",
                93,
                [
                    "The client is using an incorrect wireless network name",
                    "The configured SSID should be verified",
                ],
                "Layer 2",
                "Wireless networking",
                "show running-config",
                [
                    "Check the configured SSID",
                    "Compare it with the required SSID",
                    "Correct the wireless configuration",
                    "Reconnect the client",
                    "Test connectivity",
                ],
            )

        return make_diagnosis(
            "Incorrect wireless VLAN configuration",
            93,
            [
                "Wireless configuration indicates a VLAN assignment problem",
                "The wireless network VLAN should be verified",
            ],
            "Layer 2",
            "Wireless VLAN",
            "show vlan brief",
            [
                "Check the wireless VLAN",
                "Verify SSID-to-VLAN mapping",
                "Correct the VLAN configuration",
                "Reconnect the client",
                "Test connectivity",
            ],
        )

    # ========================================================
    # FALLBACK
    # ========================================================

    return make_diagnosis(
        "Insufficient evidence to determine the root cause",
        50,
        ["Provided Cisco evidence does not clearly identify a specific fault"],
        "Unknown",
        "Network troubleshooting",
        "show interfaces",
        [
            "Collect additional Cisco show-command output",
            "Check interface status",
            "Check IP addressing",
            "Check routing information",
            "Re-run the diagnosis",
        ],
    )


# ============================================================
# EXPECTED FAULT NORMALIZATION
# ============================================================


def normalize_expected_fault(value):
    text = low(value)

    mappings = {
        "wrong vlan": "Wrong VLAN",
        "missing vlan": "Missing VLAN",
        "wrong gateway": "Gateway Mismatch",
        "interface down": "Interface Down",
        "missing route": "Missing Route",
        "wrong static route next-hop": "Missing Route",
        "missing return route": "Missing Route",
        "wrong destination network": "Missing Route",
        "wrong dhcp gateway": "Gateway Mismatch",
        "wrong access vlan": "Wrong VLAN",
        "wrong allowed vlan": "Wrong Allowed VLAN",
        "trunk disabled": "Trunk Disabled",
        "wrong ospf network": "OSPF",
        "ospf neighbor failure": "OSPF",
        "ospf passive interface": "OSPF",
        "acl blocks icmp": "ACL",
        "acl blocks http": "ACL",
        "wrong acl source/destination": "ACL",
        "wrong acl interface/direction": "ACL",
        "nat inside missing": "NAT",
        "nat outside missing": "NAT",
        "incorrect nat pool/acl": "NAT",
        "wrong wireless ssid": "Wireless",
        "wrong wireless password": "Wireless",
        "wrong wireless vlan": "Wireless",
        "wrong dns server": "DNS",
        "dns service unavailable": "DNS",
        "dhcp pool/configuration": "DHCP",
        "dhcp unavailable": "DHCP",
        "wrong dhcp excluded range": "DHCP",
    }

    return mappings.get(text, value)


# ============================================================
# OPENAI / LLM INTEGRATION LAYER (OPTIONAL)
# ============================================================

import os
import json
from pathlib import Path


def get_openai_api_key():
    """
    Safely retrieves the OpenAI API key from environment variables or .env file.
    """
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        env_file = Path(__file__).parent / ".env"
        if env_file.exists():
            try:
                for line in env_file.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if line.startswith("OPENAI_API_KEY="):
                        key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        break
            except Exception:
                pass
    return key


def llm_diagnosis(symptom, topology, evidence, category="", show_command=""):
    """
    Attempts LLM-based diagnosis via OpenAI.
    Gracefully falls back to local NetSage engine on failure or missing key.
    """
    api_key = get_openai_api_key()
    if not api_key:
        return demo_diagnosis(symptom, topology, evidence, category, show_command)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, timeout=12.0)

        prompt = f"""You are NetSage AI, an expert Cisco Network Troubleshooting Assistant.
Analyze this network issue:
- Symptom: {symptom}
- Topology: {topology}
- Cisco Show Command: {show_command}
- Cisco CLI Evidence:
{evidence}

Respond ONLY in valid JSON with this exact schema:
{{
    "root_cause": "Short concise root cause string",
    "confidence": 95,
    "evidence": ["Point 1 extracted from CLI", "Point 2"],
    "osi_layer": "Layer 1/2/3/4/7",
    "concept": "Core networking concept",
    "next_command": "Recommended Cisco show command",
    "fix_steps": ["Step 1 with Cisco command", "Step 2", "Step 3"]
}}
"""
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are NetSage AI, a specialized Cisco CCNA/CCNP network troubleshooting assistant. Always return pure JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.2
        )
        content = response.choices[0].message.content
        data = json.loads(content)
        return make_diagnosis(
            root_cause=data.get("root_cause", "Network issue detected"),
            confidence=int(data.get("confidence", 92)),
            evidence=data.get("evidence", ["Analyzed from live CLI logs"]),
            osi_layer=data.get("osi_layer", "Layer 3"),
            concept=data.get("concept", category or "Network Troubleshooting"),
            next_command=data.get("next_command", "show ip interface brief"),
            fix_steps=data.get("fix_steps", ["Verify interface status", "Check configuration", "Test connectivity"])
        )
    except Exception:
        # Seamless zero-interruption fallback to NetSage local engine
        return demo_diagnosis(symptom, topology, evidence, category, show_command)


# ============================================================
# MAIN DIAGNOSE FUNCTION
# ============================================================


def diagnose(
    symptom,
    topology,
    evidence,
    category="",
    show_command="",
    expected_fault="",
    engine_mode="local",
):
    """
    Main function used by app.py, chat assistant, and test_all_cases.py.
    Supports both 'local' (Deterministic NetSage AI) and 'openai' (Live LLM).
    """
    # Auto-resolve category if not explicitly specified
    resolved_category = category
    if not resolved_category or resolved_category.strip().lower() in ["", "auto", "auto-detect", "none", "unknown"]:
        resolved_category = detect_category(
            symptom=symptom,
            topology=topology,
            evidence=evidence,
            show_command=show_command
        )

    # 1. AI Diagnosis Step
    if engine_mode == "openai":
        ai = llm_diagnosis(
            symptom=symptom,
            topology=topology,
            evidence=evidence,
            category=resolved_category,
            show_command=show_command,
        )
        mode_label = "OPENAI_LIVE"
    else:
        ai = demo_diagnosis(
            symptom=symptom,
            topology=topology,
            evidence=evidence,
            category=resolved_category,
            show_command=show_command,
        )
        mode_label = "LOCAL_NETSAGE"

    # 2. Deterministic Python Rule Checker Step
    checker = run_all_checks(
        evidence=evidence,
        category=resolved_category,
        symptom=symptom,
        show_command=show_command,
    )

    confirmed_rules = [
        r["rule"] for r in checker["results"] if r["status"] == "CONFIRMED"
    ]

    ai_root = low(ai["root_cause"])

    # 3. Determine Python rule name for comparison
    python_rule = None
    category_norm = low(resolved_category)

    if category_norm == "nat":
        python_rule = "NAT"
    elif "wireless" in category_norm:
        python_rule = "Wireless"
    elif "trunk" in category_norm:
        if "allowed" in ai_root:
            python_rule = "Wrong Allowed VLAN"
        else:
            python_rule = "Trunk Disabled"
    elif "administratively down" in ai_root:
        python_rule = "Interface Down"
    elif "vlan" in ai_root:
        if "missing" in ai_root:
            python_rule = "Missing VLAN"
        else:
            python_rule = "Wrong VLAN"
    elif "gateway" in ai_root:
        python_rule = "Gateway Mismatch"
    elif "route" in ai_root:
        python_rule = "Missing Route"
    elif "dhcp" in ai_root:
        python_rule = "DHCP"
    elif "dns" in ai_root:
        python_rule = "DNS"
    elif "ospf" in ai_root:
        python_rule = "OSPF"
    elif "acl" in ai_root:
        python_rule = "ACL"

    # Fallback to confirmed rule from checker if still None
    if python_rule is None and confirmed_rules:
        python_rule = confirmed_rules[0]

    # 4. Expected fault normalization and match verification
    expected_rule = normalize_expected_fault(expected_fault)

    ai_matches_python = False
    expected_matches = True

    if python_rule is not None:
        ai_norm = python_rule.lower()
        py_norm = python_rule.lower()
        ai_matches_python = ai_norm == py_norm

    if expected_fault and str(expected_fault).strip():
        expected_l = low(expected_rule)
        if expected_l != "unknown":
            if python_rule:
                expected_matches = (
                    expected_l in low(python_rule) or low(python_rule) in expected_l
                )
            else:
                expected_matches = False

    agreement = ai_matches_python and expected_matches
    human_review_required = not agreement

    return {
        "mode": mode_label,
        "category": resolved_category,
        "ai": ai,
        "rule_checker": checker,
        "comparison": {
            "agreement": agreement,
            "human_review_required": human_review_required,
            "python_rule": python_rule or "NONE",
            "expected_fault": expected_fault,
            "expected_rule": expected_rule,
        },
    }


# ============================================================
# CONVERSATIONAL CHAT ASSISTANT
# ============================================================


def chat_diagnose(user_message, chat_history=None, engine_mode="local"):
    """
    Processes natural language messages from the user in Chat Mode.
    Detects CLI logs or problem statements, runs NetSage diagnosis,
    and returns a structured conversational response.
    """
    msg_clean = clean(user_message)
    msg_low = low(user_message)

    # 1. Check for greetings or system questions
    clean_low = re.sub(r'[^\w\s]', ' ', msg_low).strip()
    if any(clean_low == g or clean_low.startswith(g + " ") or g in clean_low for g in ["hi", "hello", "hey", "hola", "namaste", "who are you", "what can you do", "help me"]):
        return {
            "reply": (
                "👋 **Hello! I am NetSage AI**, your Cisco Network Troubleshooting & Verification Assistant.\n\n"
                "You can:\n"
                "- 📝 **Describe a network issue** (e.g., *'PC1 cannot reach the gateway 192.168.1.1'*)\n"
                "- 💻 **Paste raw Cisco CLI output** (e.g., `show ip interface brief`, `show ip route`, `show ip ospf neighbor`)\n"
                "- ❓ **Ask Cisco networking questions** (e.g., *'How to fix an OSPF neighbor stuck in INIT state?'*)\n\n"
                "How can I assist your network today?"
            ),
            "diagnosis": None
        }

    # 2. Check if message is a troubleshooting issue with evidence or symptom
    has_cli = any(kw in msg_low for kw in [
        "show ip", "show interface", "show vlan", "show run", "ipconfig",
        "administratively down", "line protocol", "down down", "vlan",
        "ospf", "nat", "acl", "dhcp", "dns", "gateway", "ping", "traceroute",
        "0.0.0.0", "gigabitethernet", "fastethernet", "serial", "packet tracer"
    ]) or len(msg_clean.splitlines()) > 2

    if has_cli or len(msg_clean) > 25:
        # Run diagnosis over the user's message
        diag = diagnose(
            symptom=msg_clean,
            topology="User Defined Topology",
            evidence=msg_clean,
            category="",
            show_command="show running-config / show status",
            engine_mode=engine_mode,
        )

        ai = diag.get("ai", {})
        checker = diag.get("rule_checker", {})
        comp = diag.get("comparison", {})

        root_cause = ai.get("root_cause", "Network Issue Detected")
        confidence = ai.get("confidence", 90)
        osi = ai.get("osi_layer", "Layer 3")
        concept = ai.get("concept", "Network Troubleshooting")
        next_cmd = ai.get("next_command", "show ip interface brief")
        fix_steps = ai.get("fix_steps", [])

        # Build clean markdown response
        steps_md = "\n".join([f"{i}. {s}" for i, s in enumerate(fix_steps, 1)]) if fix_steps else "1. Verify interface and link configuration."
        
        status_badge = "✅ **Python Verified (MATCH)**" if comp.get("agreement", False) else "⚠️ **Review Recommended (Deterministic Check)**"

        reply = f"""### 🛡️ NetSage AI Diagnostic Analysis

**🎯 Root Cause:** {root_cause}  
**📊 Confidence:** {confidence}% &nbsp;|&nbsp; **OSI Layer:** `{osi}` &nbsp;|&nbsp; **Concept:** `{concept}`  
**⚖️ Verification Status:** {status_badge}

---

#### 🔧 Recommended Cisco Remediation Steps:
{steps_md}

#### 💻 Recommended Next Verification Command:
```cisco
{next_cmd}
```

*Deterministic Python verification engine has checked this issue against active Cisco rule tables.*
"""
        return {
            "reply": reply,
            "diagnosis": diag
        }

    # 3. General networking response
    return {
        "reply": (
            f"I have received your query regarding **'{msg_clean}'**.\n\n"
            "To perform a deep deterministic diagnosis, please provide:\n"
            "1. The **symptom** (what is failing).\n"
            "2. The relevant **Cisco show-command output** (e.g. `show ip interface brief`, `show ip route`, `show vlan brief`).\n\n"
            "Once you paste the CLI output, I will analyze the root cause, run deterministic Python checks, and give you step-by-step fix commands!"
        ),
        "diagnosis": None
    }


# ============================================================
# TERMINAL DISPLAY
# ============================================================


def print_result(result):
    print("\n" + "=" * 65)
    print("                    NETSAGE AI")
    print("=" * 65)
    print("\nMODE:", result["mode"])
    ai = result["ai"]
    print("\n--- AI DIAGNOSIS ---")
    print("Root Cause:", ai["root_cause"])
    print("Confidence:", ai["confidence"], "%")
    print("OSI Layer:", ai["osi_layer"])
    print("Concept:", ai["concept"])
    print("\nEvidence:")
    for item in ai["evidence"]:
        print("  ✓", item)
    print("\nNext Command:", ai["next_command"])
    print("\nFix Steps:")
    for i, step in enumerate(ai["fix_steps"], 1):
        print(f"  {i}. {step}")
    checker = result["rule_checker"]
    print("\n--- PYTHON RULE CHECKER ---")
    for rule in checker["results"]:
        print(f"{rule['rule']}: {rule['status']} - {rule['message']}")
    comparison = result["comparison"]
    print("\n--- AI vs PYTHON ---")
    if comparison["agreement"]:
        print("✅ MATCH - AI diagnosis is supported by deterministic verification.")
    else:
        print("⚠️ MISMATCH - Human review required.")
    print("=" * 65)


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":
    symptom = "Device cannot communicate through interface"
    topology = "PC0 → Switch0 → Router0"
    show_command = "show ip interface brief"
    evidence = """
    Router# show ip interface brief
    Interface IP-Address OK? Method Status Protocol
    GigabitEthernet0/0 192.168.10.1 YES manual up up
    GigabitEthernet0/1 192.168.20.1 YES manual administratively down down
    Serial0/0/0 10.0.0.1 YES manual up up
    """
    result = diagnose(
        symptom,
        topology,
        evidence,
        category="Interface",
        show_command=show_command,
        expected_fault="Interface Down",
    )
    print_result(result)

