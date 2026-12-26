"""Fixed sample records: items, parties and people.

Every name here is made up. Pictures are the original illustrations in
public/images (made by scripts/dev/make_product_images.py and
make_avatars.py).
"""

IMG = "/assets/rnd_demo/images/products/{}.svg"
AVATAR = "/assets/rnd_demo/images/avatars/a{:02d}.svg"

ITEM_GROUPS = ["Electronics", "Office Furniture", "Automation"]

# code, name, group, HSN, buying rate, selling rate, opening qty, description
ITEMS = [
	("laptop", "Laptop 14\" Pro", "Electronics", "84713010", 52000, 64900, 25, "14 inch laptop, 16 GB RAM, 512 GB SSD"),
	("monitor", "Monitor 27\" QHD", "Electronics", "85285200", 14500, 18900, 30, "27 inch QHD IPS monitor"),
	("smartphone", "Smartphone X5", "Electronics", "85171300", 17500, 22999, 40, "6.5 inch smartphone, 128 GB"),
	("tablet", "Tablet 11\"", "Electronics", "84713010", 21000, 26990, 18, "11 inch tablet with stylus support"),
	("headphones", "Wireless Headphones", "Electronics", "85183000", 3200, 4499, 60, "Over-ear, noise cancelling"),
	("keyboard", "Mechanical Keyboard", "Electronics", "84716060", 2100, 2999, 70, "Full size, backlit"),
	("mouse", "Wireless Mouse", "Electronics", "84716060", 650, 999, 120, "Silent click, 2.4 GHz"),
	("smartwatch", "Smart Watch S2", "Electronics", "85176290", 4200, 5999, 35, "AMOLED, heart rate, GPS"),
	("speaker", "Bookshelf Speaker", "Electronics", "85182200", 5400, 7499, 20, "Pair, 40 W"),
	("router", "Wi-Fi 6 Router", "Electronics", "85176290", 3600, 4999, 45, "Dual band, 4 antennas"),
	("printer", "Laser Printer", "Electronics", "84433210", 11200, 14499, 12, "Mono laser, duplex, Wi-Fi"),
	("camera", "Mirrorless Camera", "Electronics", "85258900", 48000, 58990, 8, "24 MP with 18-55 mm lens"),
	("plc", "PLC Controller 16 I/O", "Automation", "85371000", 9800, 13500, 15, "16 I/O programmable controller"),
	("relay", "Relay Module 4 Ch", "Automation", "85364900", 420, 690, 150, "4 channel 24 V relay board"),
	("office_chair", "Ergonomic Office Chair", "Office Furniture", "94013000", 6200, 8999, 40, "Mesh back, adjustable arms"),
	("desk", "Work Desk 140 cm", "Office Furniture", "94033090", 7800, 10999, 22, "Engineered wood, 3 drawers"),
	("sofa", "Reception Sofa 3 Seater", "Office Furniture", "94016100", 18500, 25990, 6, "Fabric, solid wood legs"),
	("bookshelf", "Bookshelf 5 Tier", "Office Furniture", "94033090", 4300, 5999, 16, "Open shelf, walnut finish"),
	("filing_cabinet", "Steel Filing Cabinet", "Office Furniture", "94031090", 6900, 9499, 14, "3 drawer, lockable"),
	("conference_table", "Conference Table 8 Seater", "Office Furniture", "94033090", 24000, 32990, 4, "Oval, cable port"),
	("table_lamp", "LED Table Lamp", "Office Furniture", "94052090", 900, 1499, 55, "Warm white, dimmable"),
	("bar_stool", "Bar Stool", "Office Furniture", "94017900", 1800, 2699, 30, "Wooden seat, steel frame"),
]

CUSTOMERS = [
	("Aarav Technologies Pvt Ltd", "Commercial"),
	("Bluepeak Interiors", "Commercial"),
	("Cityline Electronics", "Commercial"),
	("Deccan Office Solutions", "Commercial"),
	("Evergreen Schools Trust", "Non Profit"),
	("Futura Coworking LLP", "Commercial"),
	("Greenfield Hospitals", "Commercial"),
	("Horizon Automation Works", "Commercial"),
	("Indus Retail Mart", "Commercial"),
	("Jaipur Design Studio", "Commercial"),
	("Kaveri Engineering", "Commercial"),
	("Lotus Hotels & Resorts", "Commercial"),
]

SUPPLIERS = [
	("Nova Components Pvt Ltd", "Electronics"),
	("Orbit Devices India", "Electronics"),
	("Pinewood Furniture Co", "Furniture"),
	("Quartz Steel Works", "Furniture"),
	("Redline Controls", "Automation"),
	("Sapphire Distributors", "Electronics"),
]

# first, last, department (without company suffix), designation
# Even rows use the even (women's) avatars, see make_avatars.py.
EMPLOYEES = [
	("Rohan", "Mehta", "Management", "Managing Director"),
	("Ananya", "Iyer", "Human Resources", "HR Manager"),
	("Vikram", "Singh", "Sales", "Sales Manager"),
	("Priya", "Nair", "Accounts", "Accountant"),
	("Arjun", "Reddy", "Sales", "Sales Executive"),
	("Sneha", "Kulkarni", "Marketing", "Marketing Manager"),
	("Karan", "Malhotra", "Purchase", "Purchase Manager"),
	("Kavya", "Sharma", "Human Resources", "HR Executive"),
	("Aditya", "Joshi", "Operations", "Operations Manager"),
	("Meera", "Pillai", "Accounts", "Finance Manager"),
	("Rahul", "Verma", "Dispatch", "Store Keeper"),
	("Divya", "Menon", "Customer Service", "Support Executive"),
	("Siddharth", "Rao", "Research & Development", "Engineer"),
	("Pooja", "Desai", "Quality Management", "Quality Analyst"),
	("Nikhil", "Gupta", "Production", "Production Supervisor"),
	("Ishita", "Banerjee", "Marketing", "Designer"),
	("Manish", "Patel", "Sales", "Sales Executive"),
	("Riya", "Kapoor", "Legal", "Legal Advisor"),
	("Sameer", "Khan", "Research & Development", "Software Developer"),
	("Neha", "Chatterjee", "Customer Service", "Support Executive"),
	("Amit", "Saxena", "Production", "Technician"),
	("Tanvi", "Bhatt", "Accounts", "Accounts Executive"),
	("Harsh", "Agarwal", "Purchase", "Purchase Executive"),
	("Shreya", "Mishra", "Human Resources", "Recruiter"),
	("Varun", "Chauhan", "Operations", "Operations Executive"),
	("Aditi", "Ghosh", "Research & Development", "Product Manager"),
	("Deepak", "Yadav", "Dispatch", "Delivery Coordinator"),
	("Nisha", "Thomas", "Sales", "Business Development Executive"),
	("Gaurav", "Bose", "Production", "Technician"),
	("Sanya", "Arora", "Quality Management", "Quality Analyst"),
	("Kunal", "Shetty", "Research & Development", "Engineer"),
	("Lavanya", "Krishnan", "Marketing", "Content Writer"),
]

HOLIDAYS = [  # (month, day, description) in the demo year
	(1, 26, "Republic Day"),
	(3, 4, "Holi"),
	(4, 14, "Ambedkar Jayanti"),
	(5, 1, "Labour Day"),
	(8, 15, "Independence Day"),
	(10, 2, "Gandhi Jayanti"),
	(10, 20, "Dussehra"),
	(11, 8, "Diwali"),
	(12, 25, "Christmas"),
]

JOBS = [
	("Senior Sales Executive", "Sales", 3),
	("Embedded Engineer", "Research & Development", 2),
	("Accounts Assistant", "Accounts", 1),
]

APPLICANTS = [
	("Ritika Sen", "Senior Sales Executive"),
	("Mohit Jain", "Senior Sales Executive"),
	("Farhan Ali", "Embedded Engineer"),
	("Swati Pandey", "Embedded Engineer"),
	("Yash Tiwari", "Accounts Assistant"),
]

DEMO_ROLES = [
	"Accounts User", "Accounts Manager", "Sales User", "Sales Manager", "Purchase User", "Purchase Manager",
	"Stock User", "Stock Manager", "Item Manager", "Manufacturing User", "Projects User", "Support Team",
	"HR User", "HR Manager", "Employee", "Leave Approver", "Expense Approver", "Quality Manager",
	"Maintenance User", "Analytics", "Report Manager",
	# rndstore_erp's department desks (skipped if a role does not exist)
	"RnD Executive", "RnD Store Manager", "RnD Store User", "RnD Payroll Manager", "RnD Payroll User",
]
