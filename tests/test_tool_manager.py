import unittest

from core.tool_manager import ToolManager


class ToolManagerTests(unittest.TestCase):
    def test_inventory_contains_expected_tools(self):
        names = [item["name"] for item in ToolManager.inventory()]
        self.assertEqual(
            names,
            ["Hydra", "John", "Nmap", "SQLmap", "Nikto", "Gobuster"],
        )

    def test_unknown_tool_is_rejected(self):
        with self.assertRaises(ValueError):
            ToolManager.check_tool("UnknownTool")

    def test_summary_counts_are_consistent(self):
        result = ToolManager.summary()
        self.assertEqual(
            result["total"],
            result["installed"] + result["missing"],
        )


if __name__ == "__main__":
    unittest.main()
