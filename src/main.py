import argparse
import csv
from collections import defaultdict
from statistics import median
from tabulate import tabulate

def parse_args(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--files', nargs='+', required=True)
    parser.add_argument('--report', required=True)

    return parser.parse_args(args)

def load_data(files):
    data = defaultdict(list)

    for file in files:
        try:
            with open(file, newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    student = row['student']
                    coffee = float(row['coffee_spent'])
                    data[student].append(coffee)
        except FileNotFoundError:
            print(f'File "{file}" not found.')
        except Exception as e:
            print(f"Failed to process {file}: {e}")

    return data


def build_median_coffee_report(data):
    result = []

    for student, values in data.items():
        med = median(values)
        result.append((student, med))

    result.sort(key=lambda x: x[1], reverse=True)

    return result


def main():
    args = parse_args()

    data = load_data(args.files)

    if not data:
        print('No data provided.')
        exit()

    if args.report == 'median-coffee':
        report = build_median_coffee_report(data)

        print(tabulate(report, headers=['Student', 'Median coffee spent'], tablefmt='grid'))
    else:
        print(f"Unknown report type: {args.report}")


if __name__ == '__main__':
    main()
