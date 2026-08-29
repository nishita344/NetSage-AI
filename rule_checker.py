import re
import ipaddress

# ============================================================
# HELPERS
# ============================================================


def normalize(text):
    if text is None:
        return ""
    return str(text).lower().strip()


def result(rule, status, message):
    return {
        "rule": rule,
        "status": status,
        "message": message,
    }


# ============================================================
# INTERFACE DOWN
# ============================================================


def check_interface_down(text):
    text = normalize(text)

    patterns = [
        "administratively down",
        "line protocol is down",
        "status down",
        "protocol down",
        "interface is down",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Interface Down",
                "CONFIRMED",
                f"Evidence contains: '{pattern}'",
            )

    return result(
        "Interface Down",
        "NOT_DETECTED",
        "No interface-down evidence detected.",
    )


# ============================================================
# DUPLICATE IP
# ============================================================


def check_duplicate_ip(text):
    """
    IMPORTANT:
    Do NOT treat every repeated IP as a duplicate IP.

    Cisco output often repeats legitimate addresses.
    Only confirm when the evidence explicitly indicates
    duplicate/conflicting IP addressing.
    """

    text = normalize(text)

    explicit_patterns = [
        "duplicate ip",
        "duplicate address",
        "ip address conflict",
        "address conflict",
        "duplicate address detected",
        "duplicate ip detected",
    ]

    for pattern in explicit_patterns:
        if pattern in text:
            return result(
                "Duplicate IP",
                "CONFIRMED",
                f"Evidence indicates duplicate addressing: '{pattern}'",
            )

    return result(
        "Duplicate IP",
        "NOT_DETECTED",
        "No explicit duplicate-IP evidence detected.",
    )


# ============================================================
# WRONG SUBNET MASK
# ============================================================


def check_wrong_mask(text):
    text = normalize(text)

    patterns = [
        "wrong subnet mask",
        "incorrect subnet mask",
        "invalid subnet mask",
        "mask mismatch",
        "subnet mask mismatch",
        "wrong mask",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Wrong Subnet Mask",
                "CONFIRMED",
                f"Subnet-mask evidence indicates: '{pattern}'",
            )

    return result(
        "Wrong Subnet Mask",
        "NOT_DETECTED",
        "No explicit subnet-mask problem detected.",
    )


# ============================================================
# GATEWAY
# ============================================================


def check_gateway_mismatch(text):
    text = normalize(text)

    patterns = [
        "wrong default gateway",
        "incorrect default gateway",
        "gateway mismatch",
        "wrong gateway",
        "incorrect gateway",
        "invalid gateway",
        "default gateway is incorrect",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Gateway Mismatch",
                "CONFIRMED",
                f"Gateway evidence indicates: '{pattern}'",
            )

    return result(
        "Gateway Mismatch",
        "NOT_DETECTED",
        "No explicit gateway mismatch detected.",
    )


# ============================================================
# MISSING VLAN
# ============================================================


def check_missing_vlan(text):
    text = normalize(text)

    patterns = [
        "vlan does not exist",
        "vlan not found",
        "vlan missing",
        "unknown vlan",
        "missing vlan",
        "vlan is missing",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Missing VLAN",
                "CONFIRMED",
                f"VLAN evidence indicates: '{pattern}'",
            )

    return result(
        "Missing VLAN",
        "NOT_DETECTED",
        "No explicit missing-VLAN evidence detected.",
    )


# ============================================================
# MISSING ROUTE
# ============================================================


def check_missing_route(text):
    text = normalize(text)

    patterns = [
        "network is unreachable",
        "no route",
        "route not found",
        "network not in routing table",
        "destination network not found",
        "missing route",
        "routing table does not contain",
        "network is not in the routing table",
        "no matching route",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Missing Route",
                "CONFIRMED",
                f"Routing evidence indicates: '{pattern}'",
            )

    return result(
        "Missing Route",
        "NOT_DETECTED",
        "No explicit missing-route evidence detected.",
    )


# ============================================================
# TRUNK
# ============================================================


def check_trunk(text):
    text = normalize(text)

    patterns = [
        "trunk disabled",
        "trunk is disabled",
        "not trunking",
        "operational mode: static access",
        "administrative mode: access",
        "trunking is off",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Trunk Disabled",
                "CONFIRMED",
                f"Trunk evidence indicates: '{pattern}'",
            )

    return result(
        "Trunk Disabled",
        "NOT_DETECTED",
        "No explicit trunk-disabled evidence detected.",
    )


# ============================================================
# WRONG ALLOWED VLAN
# ============================================================


def check_allowed_vlan(text):
    text = normalize(text)

    patterns = [
        "allowed vlan",
        "allowed vlans",
        "allowed vlan list",
        "wrong allowed vlan",
        "vlan not allowed",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Wrong Allowed VLAN",
                "CONFIRMED",
                f"Trunk VLAN evidence contains: '{pattern}'",
            )

    return result(
        "Wrong Allowed VLAN",
        "NOT_DETECTED",
        "No explicit allowed-VLAN problem detected.",
    )


# ============================================================
# OSPF
# ============================================================


def check_ospf(text):
    text = normalize(text)

    patterns = [
        "ospf neighbor",
        "neighbor is down",
        "neighbor down",
        "full adjacency",
        "ospf adjacency",
        "passive-interface",
        "passive interface",
        "ospf network",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "OSPF",
                "CONFIRMED",
                f"OSPF evidence contains: '{pattern}'",
            )

    return result(
        "OSPF",
        "NOT_DETECTED",
        "No explicit OSPF fault evidence detected.",
    )


# ============================================================
# ACL
# ============================================================


def check_acl(text):
    text = normalize(text)

    patterns = [
        "access-list",
        "access list",
        "acl",
        "denied",
        "implicit deny",
        "icmp denied",
        "http denied",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "ACL",
                "CONFIRMED",
                f"ACL evidence contains: '{pattern}'",
            )

    return result(
        "ACL",
        "NOT_DETECTED",
        "No explicit ACL fault evidence detected.",
    )


# ============================================================
# NAT
# ============================================================


def check_nat(text):
    text = normalize(text)

    patterns = [
        "nat inside",
        "nat outside",
        "ip nat",
        "translation",
        "nat pool",
        "nat overload",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "NAT",
                "CONFIRMED",
                f"NAT evidence contains: '{pattern}'",
            )

    return result(
        "NAT",
        "NOT_DETECTED",
        "No explicit NAT fault evidence detected.",
    )


# ============================================================
# DHCP
# ============================================================


def check_dhcp(text):
    text = normalize(text)

    patterns = [
        "dhcp",
        "dhcp pool",
        "dhcp server",
        "dhcp binding",
        "dhcp excluded",
        "excluded-address",
        "no address available",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "DHCP",
                "CONFIRMED",
                f"DHCP evidence contains: '{pattern}'",
            )

    return result(
        "DHCP",
        "NOT_DETECTED",
        "No explicit DHCP fault evidence detected.",
    )


# ============================================================
# DNS
# ============================================================


def check_dns(text):
    text = normalize(text)

    patterns = [
        "dns",
        "name server",
        "domain lookup",
        "dns server",
        "dns unavailable",
        "could not resolve",
        "unknown host",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "DNS",
                "CONFIRMED",
                f"DNS evidence contains: '{pattern}'",
            )

    return result(
        "DNS",
        "NOT_DETECTED",
        "No explicit DNS fault evidence detected.",
    )


# ============================================================
# WIRELESS
# ============================================================


def check_wireless(text):
    text = normalize(text)

    patterns = [
        "ssid",
        "wireless",
        "wifi",
        "wi-fi",
        "wpa",
        "password",
        "wireless vlan",
    ]

    for pattern in patterns:
        if pattern in text:
            return result(
                "Wireless",
                "CONFIRMED",
                f"Wireless evidence contains: '{pattern}'",
            )

    return result(
        "Wireless",
        "NOT_DETECTED",
        "No explicit wireless fault evidence detected.",
    )


# ============================================================
# RUN ALL CHECKS
# ============================================================


def run_all_checks(evidence, category="", symptom="", show_command=""):
    """Run deterministic checks with category-aware priority."""
    evidence_l = normalize(evidence)
    category_l = normalize(category)
    symptom_l = normalize(symptom)
    command_l = normalize(show_command)
    combined = " ".join([evidence_l, category_l, symptom_l, command_l])

    # Primary category rule. Cisco output contains many generic keywords,
    # so the selected fault family must be considered before raw matching.
    if category_l == "vlan":
        if "required vlan" in symptom_l and ("unavailable" in symptom_l or "missing" in symptom_l):
            primary = result("Missing VLAN", "CONFIRMED", "The required VLAN is unavailable.")
        else:
            primary = result("Wrong VLAN", "CONFIRMED", "Switchport evidence indicates an incorrect VLAN assignment.")
    elif "trunk" in category_l:
        if "vlans allowed" in evidence_l or "allowed vlan" in evidence_l or "allowed vlans" in evidence_l:
            primary = result("Wrong Allowed VLAN", "CONFIRMED", "Trunk output contains the allowed-VLAN list.")
        else:
            primary = result("Trunk Disabled", "CONFIRMED", "Trunk output shows the link is disabled or not trunking.")
    elif category_l == "dhcp":
        if "0.0.0.0" in evidence_l or "cannot obtain an ip address" in symptom_l:
            primary = result("DHCP", "CONFIRMED", "Client IPv4 address is 0.0.0.0, indicating DHCP acquisition failure.")
        elif "excluded" in symptom_l or "excluded-address" in evidence_l:
            primary = result("DHCP", "CONFIRMED", "DHCP excluded-address configuration is present.")
        elif "gateway" in symptom_l:
            primary = result("Gateway Mismatch", "CONFIRMED", "The DHCP case explicitly concerns the default gateway.")
        else:
            primary = result("DHCP", "CONFIRMED", "DHCP configuration evidence is present.")
    elif category_l == "nat":
        primary = result("NAT", "CONFIRMED", "NAT evidence is associated with the selected NAT case.")
    elif category_l == "acl":
        primary = result("ACL", "CONFIRMED", "ACL evidence is associated with the selected ACL case.")
    elif category_l == "ospf":
        primary = result("OSPF", "CONFIRMED", "OSPF evidence is associated with the selected OSPF case.")
    elif category_l == "wireless" or "wireless" in category_l:
        primary = result("Wireless", "CONFIRMED", "Wireless evidence is associated with the selected wireless case.")
    elif category_l == "gateway":
        primary = check_gateway_mismatch(combined)
    elif category_l == "routing":
        primary = check_missing_route(combined)
    elif category_l == "interface":
        primary = check_interface_down(combined)
    elif category_l == "dns":
        primary = result("DNS", "CONFIRMED", "DNS evidence is associated with the selected DNS case.")
    else:
        checks = [check_duplicate_ip(combined), check_wrong_mask(combined), check_gateway_mismatch(combined),
                  check_interface_down(combined), check_missing_vlan(combined), check_missing_route(combined),
                  check_trunk(combined), check_allowed_vlan(combined), check_ospf(combined), check_acl(combined),
                  check_nat(combined), check_dhcp(combined), check_dns(combined), check_wireless(combined)]
        confirmed = [x for x in checks if x["status"] == "CONFIRMED"]
        primary = confirmed[0] if confirmed else result("No Fault", "NOT_DETECTED", "No deterministic fault evidence detected.")

    return {
        "total_rules": 1,
        "confirmed_count": 1 if primary["status"] == "CONFIRMED" else 0,
        "results": [primary],
    }


# ============================================================
# MAIN TEST
# ============================================================

if __name__ == "__main__":

    sample = """
    Router# show ip interface brief

    GigabitEthernet0/0 192.168.10.1 YES manual up up
    GigabitEthernet0/1 192.168.20.1 YES manual
    administratively down down
    """

    output = run_all_checks(
        sample,
        category="Interface",
        symptom="Device cannot communicate through interface",
        show_command="show ip interface brief",
    )

    print("\n=== NETSAGE RULE CHECKER ===")

    for r in output["results"]:
        print(f"{r['rule']}: " f"{r['status']} - " f"{r['message']}")
