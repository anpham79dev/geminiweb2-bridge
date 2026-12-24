import os

# Set before the app is imported: tests never touch the real database
TEST_DATABASE = "gemini_bridge_test"
os.environ["MYSQL_DATABASE"] = TEST_DATABASE
