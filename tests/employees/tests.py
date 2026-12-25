import os
import runpy
from tempfile import TemporaryDirectory

from tests.test_case import ManagementCommandTestCase


# Tests cannot be run in parallel.
class EmployeesTestCase(ManagementCommandTestCase):
    maxDiff = None

    def test_no_args(self):
        _out, err = self.call_command(["manage.py", "makeviewmigration"])
        self.assertIn(
            "manage.py makeviewmigration: error: the following arguments are required: db_table_name, migration_name",
            err,
        )
        # Depending on the width of your console, migration_name may be on the
        # same line as the db_table_name, or it may wrap it onto the next line.
        self.assertIn(
            "{animals_pets,band_info,employees_employeelikes,food_sweets,"
            "store_productcalculations,store_purchasedproductcalculations} migration_name",
            " ".join(err),
        )

    def test_bad_db_table_name(self):
        _out, err = self.call_command(["manage.py", "makeviewmigration", "employees_employeehates", "create_view"])
        err_text = " ".join(err)
        self.assertIn(
            "manage.py makeviewmigration: error: argument db_table_name: invalid choice: 'employees_employeehates'",
            err_text,
        )
        for choice in (
            "animals_pets",
            "band_info",
            "employees_employeelikes",
            "food_sweets",
            "store_productcalculations",
            "store_purchasedproductcalculations",
        ):
            self.assertIn(choice, err_text)

    def test_no_sql_folder(self):
        out, err = self.call_command(["manage.py", "makeviewmigration", "employees_employeelikes", "create_view"])
        self.assertTupleEqual(err, ())
        self.assertTupleEqual(
            out,
            (
                "",
                "Created 'sql' folder in app 'employees'.",
                "",
                "Creating empty migration for the new SQL view.",
                "Migrations for 'employees':",
                "tests/employees/migrations/0003_create_view.py",
                "- Raw SQL operation" if self.django_version == (4, 2) else "s Raw SQL operation",
                "",
                "Created new SQL view file - 'view-employees_employeelikes-latest.sql'.",
                "",
                "Modified migration '0003_create_view' to read from 'view-employees_employeelikes-latest.sql'.",
                "",
                "Done - You can now edit 'view-employees_employeelikes-latest.sql'.",
                "",
            ),
        )
        self.assertTrue(os.path.exists("tests/employees/migrations/__init__.py"))
        self.assertTrue(os.path.exists("tests/employees/migrations/0001_initial.py"))
        self.assertTrue(os.path.exists("tests/employees/migrations/0003_create_view.py"))
        self.assertTrue(os.path.exists("tests/employees/sql/view-employees_employeelikes-latest.sql"))

        with open("VERSION") as f:
            version = f.read().strip()

        with open("tests/employees/sql/view-employees_employeelikes-latest.sql") as f:
            content = f.read()
        self.assertEqual(
            content,
            f"""/*
    This file was generated using django-view-manager {version}.
    Add the SQL for this view and then commit the changes.
    You can remove this comment before committing.

    When you have changes to make to this sql, you need to run the makeviewmigration command
    before altering the sql, so the historical sql file is created with the correct contents.

    eg.
    DROP VIEW IF EXISTS employees_employeelikes;
    CREATE VIEW
        employees_employeelikes AS
    SELECT
        1 AS id,
        42 AS employee_id,
        'Kittens' AS name
    UNION
        2 AS id,
        314 AS employee_id,
        'Puppies' AS name
*/
""",
        )

        # Test creating a second view.  The contents from the first should be copied to the new view file.
        with open("tests/employees/sql/view-employees_employeelikes-latest.sql", "w") as f:
            f.write(
                "SELECT 1 AS id, 42 AS employee_id, 'Kittens' AS name "
                "UNION 2 AS id, 314 AS employee_id, 'Puppies' AS name;\n"
            )

        out, err = self.call_command(
            ["manage.py", "makeviewmigration", "employees_employeelikes", "add_date_to_employee_likes"]
        )
        self.assertTupleEqual(err, ())
        self.assertTupleEqual(
            out,
            (
                "",
                "Creating empty migration for the SQL changes.",
                "Migrations for 'employees':",
                "tests/employees/migrations/0004_add_date_to_employee_likes.py",
                "- Raw SQL operation" if self.django_version == (4, 2) else "s Raw SQL operation",
                "",
                "Created historical SQL view file - 'view-employees_employeelikes-0003.sql'.",
                "",
                "Modified migration '0003_create_view' to read from 'view-employees_employeelikes-0003.sql'.",
                "",
                "Modified migration '0004_add_date_to_employee_likes' to read from "  # No comma here
                "'view-employees_employeelikes-latest.sql' and 'view-employees_employeelikes-0003.sql'.",
                "",
                "Done - You can now edit 'view-employees_employeelikes-latest.sql'.",
                "",
            ),
        )
        self.assertTrue(os.path.exists("tests/employees/migrations/0004_add_date_to_employee_likes.py"))
        self.assertTrue(os.path.exists("tests/employees/sql/view-employees_employeelikes-0003.sql"))
        self.assertTrue(os.path.exists("tests/employees/sql/view-employees_employeelikes-latest.sql"))
        with open("tests/employees/sql/view-employees_employeelikes-latest.sql") as f:
            content = f.read()

        self.assertEqual(
            content,
            f"""/*
    This file was generated using django-view-manager {version}.
    Modify the SQL for this view and then commit the changes.
    You can remove this comment before committing.

    When you have changes to make to this sql, you need to run the makeviewmigration command
    before altering the sql, so the historical sql file is created with the correct contents.
*/
SELECT 1 AS id, 42 AS employee_id, 'Kittens' AS name UNION 2 AS id, 314 AS employee_id, 'Puppies' AS name;
""",
        )

        # Import both migrations from outside the project, after the first SQL file was archived.
        migrations_dir = os.path.abspath("tests/employees/migrations")
        original_dir = os.getcwd()
        with TemporaryDirectory() as other_dir:
            try:
                os.chdir(other_dir)
                first = runpy.run_path(os.path.join(migrations_dir, "0003_create_view.py"))
                second = runpy.run_path(os.path.join(migrations_dir, "0004_add_date_to_employee_likes.py"))
            finally:
                os.chdir(original_dir)
        self.assertEqual(first["forward_sql_filename"], "view-employees_employeelikes-0003.sql")
        self.assertEqual(second["reverse_sql"], first["forwards_sql"])
        self.assertEqual(second["forwards_sql"], content)

        # Test creating a third view.  The contents from the first should be copied to the new view file.
        with open("tests/employees/sql/view-employees_employeelikes-latest.sql", "w") as f:
            f.write(
                f"""/*
    This file was generated using django-view-manager {version}.
    Modify the SQL for this view and then commit the changes.
    You can remove this comment before committing.

    When you have changes to make to this sql, you need to run the makeviewmigration command
    before altering the sql, so the historical sql file is created with the correct contents.
*/
SELECT 1 AS id, 42 AS employee_id, 'Kittens' AS name, now() as when """
                "UNION 2 AS id, 314 AS employee_id, 'Puppies' AS name, now() as when;\n"
            )

        # Remove the generated line from the 'latest' migration, so we run the code to add it back in.
        with open("tests/employees/migrations/0004_add_date_to_employee_likes.py", "r+") as f:
            lines = f.readlines()
            modified_line_no = 0
            for line_no, line in enumerate(lines):
                if line.find("Modified using django-view-manager") != -1:
                    modified_line_no = line_no
                    break
            # Remove the line
            lines[modified_line_no : modified_line_no + 1] = []
            f.seek(0)
            f.truncate(0)
            f.writelines(lines)

        out, err = self.call_command(
            ["manage.py", "makeviewmigration", "employees_employeelikes", "add_rating_to_employee_likes"]
        )
        self.assertTupleEqual(err, ())

        modified_migration_text = (  # Added here, so we don't go over 120 characters on a line.
            "Modified migration '0004_add_date_to_employee_likes' to read from 'view-employees_employeelikes-0004.sql'."
        )
        self.assertTupleEqual(
            out,
            (
                "",
                "Creating empty migration for the SQL changes.",
                "Migrations for 'employees':",
                "tests/employees/migrations/0005_add_rating_to_employee_likes.py",
                "- Raw SQL operation" if self.django_version == (4, 2) else "s Raw SQL operation",
                "",
                "Created historical SQL view file - 'view-employees_employeelikes-0004.sql'.",
                "",
                modified_migration_text,
                "",
                "Modified migration '0005_add_rating_to_employee_likes' to read from "  # No comma here
                "'view-employees_employeelikes-latest.sql' and 'view-employees_employeelikes-0004.sql'.",
                "",
                "Done - You can now edit 'view-employees_employeelikes-latest.sql'.",
                "",
            ),
        )
        self.assertTrue(os.path.exists("tests/employees/migrations/0004_add_date_to_employee_likes.py"))
        self.assertTrue(os.path.exists("tests/employees/migrations/0005_add_rating_to_employee_likes.py"))
        self.assertTrue(os.path.exists("tests/employees/sql/view-employees_employeelikes-0003.sql"))
        self.assertTrue(os.path.exists("tests/employees/sql/view-employees_employeelikes-0004.sql"))
        self.assertTrue(os.path.exists("tests/employees/sql/view-employees_employeelikes-latest.sql"))
        with open("tests/employees/sql/view-employees_employeelikes-latest.sql") as f:
            content = f.read()

        sql = (  # Added here, so we don't go over 120 characters on a line.
            "SELECT 1 AS id, 42 AS employee_id, 'Kittens' AS name, now() as when "
            "UNION 2 AS id, 314 AS employee_id, 'Puppies' AS name, now() as when;"
        )

        self.assertEqual(
            content,
            f"""/*
    This file was generated using django-view-manager {version}.
    Modify the SQL for this view and then commit the changes.
    You can remove this comment before committing.

    When you have changes to make to this sql, you need to run the makeviewmigration command
    before altering the sql, so the historical sql file is created with the correct contents.
*/
{sql}
""",
        )
