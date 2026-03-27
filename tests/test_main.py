import pytest
from src.main import parse_args, load_data, build_median_coffee_report, main
from unittest.mock import patch


class TestParseArgs:
    def test_parse_args_valid(self):
        args = parse_args(['--files', 'a.csv', 'b.csv', '--report', 'median-coffee'])

        assert args.files == ['a.csv', 'b.csv']
        assert args.report == 'median-coffee'

    def test_parse_args_missing_files(self):
        with pytest.raises(SystemExit):
            parse_args(['--report', 'median-coffee'])

    def test_parse_args_missing_report(self):
        with pytest.raises(SystemExit):
            parse_args(['--files', 'a.csv'])


class TestLoadData:
    def test_load_data_one_file(self, tmp_path):
        file = tmp_path / "data.csv"

        file.write_text(
            "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
            "Алексей Смирнов,2024-06-06,480,4.0,13,устал,Физика\n"
            "Алексей Смирнов,2024-06-07,530,3.5,15,зомби,Физика\n"
            "Иван Кузнецов,2024-06-06,650,2.5,16,зомби,Физика\n",
            encoding="utf-8"
        )

        result = load_data([str(file)])

        assert result == {
            "Алексей Смирнов": [480.0, 530.0],
            "Иван Кузнецов": [650.0]
        }

    def test_load_data_multiple_files(self, tmp_path):
        file1 = tmp_path / "data1.csv"
        file2 = tmp_path / "data2.csv"

        file1.write_text(
            "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
            "Алексей Смирнов,2024-06-06,480,4.0,13,устал,Физика\n"
            "Алексей Смирнов,2024-06-07,530,3.5,15,зомби,Физика\n"
            "Иван Кузнецов,2024-06-06,650,2.5,16,зомби,Физика\n",
            encoding="utf-8"
        )

        file2.write_text(
            "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
            "Алексей Смирнов,2024-06-11,520,3.5,15,зомби,Программирование\n"
            "Алексей Смирнов,2024-06-12,580,3.0,17,не выжил,Программирование\n"
            "Елена Волкова,2024-06-12,380,4.5,11,устал,Программирование\n",
            encoding="utf-8"
        )

        result = load_data([str(file1), str(file2)])

        assert result == {
            "Алексей Смирнов": [480.0, 530.0, 520.0, 580.0],
            "Иван Кузнецов": [650.0],
            "Елена Волкова": [380.0]
        }

    def test_load_data_file_not_found(self, capsys):
        result = load_data(["missing.csv"])

        captured = capsys.readouterr()

        assert 'not found' in captured.out
        assert result == {}


class TestBuildMedianCoffeeReport:
    def test_build_median_coffee_report_valid(self):
        data = {
            "Иван": [100, 200, 300],
            "Анна": [50, 150]
        }

        result = build_median_coffee_report(data)

        assert result == [
            ("Иван", 200),
            ("Анна", 100)
        ]

    def test_build_median_coffee_report_with_empty_data(self):
        data = {}
        result = build_median_coffee_report(data)
        assert result == []

    def test_build_median_coffee_report_sort(self):
        data = {
            "A": [100],
            "B": [300],
            "C": [200],
        }

        result = build_median_coffee_report(data)

        medians = [x[1] for x in result]

        assert medians == sorted(medians, reverse=True)

class TestMain:
    def test_main_valid(self, capsys):
        fake_args = type("Args", (), {
            "files": ["file.csv"],
            "report": "median-coffee"
        })()

        fake_data = {
            "Иван": [100, 200, 300]
        }

        fake_report = [
            ("Иван", 200)
        ]

        with patch("src.main.parse_args", return_value=fake_args), \
                patch("src.main.load_data", return_value=fake_data), \
                patch("src.main.build_median_coffee_report", return_value=fake_report):
            main()

        captured = capsys.readouterr()

        assert "Иван" in captured.out
        assert "200" in captured.out


    def test_main_no_data(self, capsys):
        fake_args = type("Args", (), {
            "files": ["file.csv"],
            "report": "median-coffee"
        })()

        with patch("src.main.parse_args", return_value=fake_args), \
                patch("src.main.load_data", return_value={}):

            try:
                main()
            except SystemExit:
                pass

        captured = capsys.readouterr()

        assert "No data provided" in captured.out
