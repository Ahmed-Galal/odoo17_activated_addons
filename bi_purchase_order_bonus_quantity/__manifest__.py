# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.
{
    'name': "Purchase Bonus Quantity",
    'version': '17.0.0.0',
    'category': 'Purchase',
    'summary': "Bonus Quantity on Purchase Order Quantity Bonus on Request for Quotation Bonus Quantity on Vendor Bill Bonus Qty on Purchase Demanded Quantity for Purchase Order Quantity of Bonus Products Qty on RFQ Purchase Quantity Bonus on Supplier Bonus Quantities",
    'description': """The Purchase Order Bonus Quantity Odoo app is a powerful tool designed to manage bonus quantity offers within the purchase order process. This app helps users to add bonus quantity for each product into the purchase order, bonus quantity price will not affect the purchase total, but user can receive the total quantity in the receipt and also can see bonus quantity in vendor bill. """,
    'author': "BrowseInfo",
    'website': "https://www.browseinfo.com",
    'price': 49,
    'currency': "EUR",
    'depends': ['base','sale_management','purchase','account','stock'],
    'data': [
        'views/purchase_order_views.xml',
        'views/account_move_views.xml',
        'report/purchase_order_line_report.xml',
        'report/account_move_line.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    "license": 'OPL-1',
    'live_test_url':'https://youtu.be/9d8wDHAfFbQ',
    "images":['static/description/Purchase order bonus Quantity.gif'],
}
