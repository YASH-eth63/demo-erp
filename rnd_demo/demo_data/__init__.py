"""Sample data for the demo site.

    bench --site SITE execute rnd_demo.demo_data.run --kwargs "{'company': 'R and D Control Systems (Demo)', 'abbr': 'RCSD'}"

base:          company (setup wizard), items with pictures, parties, people, demo user
transactions:  invoices, payments, orders, attendance, leave (dated relative to today)
"""


def run(company="R and D Control Systems (Demo)", abbr="RCSD", with_transactions=1):
	from rnd_demo.demo_data import base, transactions

	base.run(company, abbr)
	if int(with_transactions):
		transactions.run()
