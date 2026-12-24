{
    'name': 'MP Transfer On Hand',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Show the on-hand quantity of each product on internal transfer lines',
    'description': """
Stock Visibility on Transfers
=============================
Adds an "On Hand" column just before "Demand" on the Operations tab of
internal transfers (Inventory > Operations > Internal).

For each line it shows the quantity currently in stock for the selected
product at the transfer's source location (including its sub-locations), in
the unit of measure of the line. The value updates as soon as a product is
chosen, and is shown in red when it is lower than the demand.

The column is hidden once the transfer is done or cancelled, since on-hand is
a live figure and would no longer describe the stock at the time of the
transfer.
""",
    'author': 'MobiPine Limited',
    'website': 'https://mobipine.com',
    'depends': ['stock'],
    'data': [
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
