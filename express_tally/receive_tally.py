from __future__ import unicode_literals

import frappe
import json

@frappe.whitelist()
def customer_group():

    payload = json.loads(frappe.request.data or "{}")
    groups = payload.get("data", [])

    tally_response = []

    for group in groups:

        group_name = group.get("customer_group_name")

        group_exists = frappe.db.exists("Customer Group", group_name)

        if not group_exists:
            try:
                doc = frappe.get_doc({
                    "doctype": "Customer Group",
                    "customer_group_name": group_name,
                    "is_group": group.get("is_group"),
                    "parent_customer_group": group.get("parent_customer_group")
                })

                doc.insert(ignore_permissions=True)

                tally_response.append({
                    'name': group_name,
                    'tally_object': 'Group',
                    'message': 'Success'
                })

            except Exception as e:
                tally_response.append({
                    'name': group_name,
                    'tally_object': 'Group',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': group_name,
                'tally_object': 'Group',
                'message': 'Already Exists'
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }

@frappe.whitelist()
def supplier_group():

    payload = json.loads(frappe.request.data or "{}")
    groups = payload.get("data", [])

    tally_response = []

    for group in groups:

        group_name = group.get("supplier_group_name")

        group_exists = frappe.db.exists("Supplier Group", group_name)

        if not group_exists:
            try:
                doc = frappe.get_doc({
                    "doctype": "Supplier Group",
                    "supplier_group_name": group_name,
                    "is_group": group.get("is_group"),
                    "parent_supplier_group": group.get("parent_supplier_group")
                })

                doc.insert(ignore_permissions=True)

                tally_response.append({
                    'name': group_name,
                    'tally_object': 'Group',
                    'message': 'Success'
                })

            except Exception as e:
                tally_response.append({
                    'name': group_name,
                    'tally_object': 'Group',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': group_name,
                'tally_object': 'Group',
                'message': 'Already Exists'
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }



@frappe.whitelist()
def item_group():

    payload = json.loads(frappe.request.data or "{}")
    stockgroups = payload.get("data", [])

    tally_response = []

    for stockgroup in stockgroups:

        group_name = stockgroup.get("item_group_name")

        group_exists = frappe.db.exists("Item Group", group_name)

        if not group_exists:
            try:
                doc = frappe.get_doc({
                    "doctype": "Item Group",
                    "item_group_name": group_name,
                    "is_group": stockgroup.get("is_group"),
                    "parent_item_group": stockgroup.get("parent_item_group")
                })

                doc.insert(ignore_permissions=True)

                tally_response.append({
                    'name': group_name,
                    'tally_object': 'Stock Group',
                    'message': 'Success'
                })

            except Exception as e:
                tally_response.append({
                    'name': group_name,
                    'tally_object': 'Stock Group',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': group_name,
                'tally_object': 'Stock Group',
                'message': 'Already Exists'
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }


@frappe.whitelist()
def warehouse():

    payload = json.loads(frappe.request.data or "{}")
    warehouses = payload.get("data", [])

    tally_response = []

    for warehouse in warehouses:

        warehouse_name = warehouse.get("warehouse_name")

        is_exists = frappe.db.exists("Warehouse", warehouse_name)

        if not is_exists:
            try:
                doc = frappe.get_doc({
                    "doctype": "Warehouse",
                    "warehouse_name": warehouse_name,
                    "is_group": warehouse.get("is_group"),
                    "parent_warehouse": warehouse.get("parent_warehouse"),
                    "company": warehouse.get("company")
                })

                doc.insert(ignore_permissions=True)

                tally_response.append({
                    'name': warehouse_name,
                    'tally_object': 'Godown',
                    'message': 'Success'
                })

            except Exception as e:
                tally_response.append({
                    'name': warehouse_name,
                    'tally_object': 'Godown',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': warehouse_name,
                'tally_object': 'Godown',
                'message': 'Already Exists'
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }


@frappe.whitelist()
def customer():

    payload = json.loads(frappe.request.data or "{}")
    customers = payload.get("data", [])

    tally_response = []

    for customer in customers:

        cust_code = customer.get('customer_code') or customer.get('customer_name')

        is_exists = frappe.db.exists("Customer", cust_code)

        if not is_exists:
            try:

                create_account(customer)

                doc = frappe.get_doc(customer)
                doc.name = cust_code
                doc.insert(ignore_permissions=True)

                create_contact(customer)
                create_address(customer)

                tally_response.append({
                    'name': cust_code,
                    'tally_object': 'Ledger',
                    'message': 'Success'
                })

            except Exception as e:

                frappe.log_error(frappe.get_traceback(), "Customer Sync Error")

                tally_response.append({
                    'name': cust_code,
                    'tally_object': 'Ledger',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': cust_code,
                'tally_object': 'Ledger',
                'message': 'Already Exists'
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }


@frappe.whitelist()
def customer_opening():

    payload = json.loads(frappe.request.data or "{}")
    bills = payload.get("data", [])

    tally_response = []

    for b in bills:

        for bill in b.get("bills", []):

            try:

                if frappe.db.exists("Sales Invoice", bill["bill_name"]):
                    inv = frappe.get_doc("Sales Invoice", bill["bill_name"])
                    if inv.docstatus == 1:
                        inv.cancel()
                    inv.delete()

                is_return = int(bill.get("is_return", 0))
                qty = -1 if is_return else 1
                rate = abs(bill["amount"])

                req = {
                    "doctype": "Sales Invoice",
                    "remarks": bill["bill_name"],
                    "customer": bill["customer"],
                    "customer_name": bill["customer"],
                    "company": bill["company"],
                    "set_posting_time": 1,
                    "posting_date": bill["posting_date"],
                    "due_date": bill["due_date"],
                    "debit_to": bill["debit_to"],
                    "is_opening": "Yes",
                    "is_return": is_return,
                    "disable_rounded_total": 1,
                    "against_income_account": bill["against_income_account"],

                    "items": [
                        {
                            "item_name": "Opening Invoice Item",
                            "description": "Opening Invoice Item",
                            "qty": qty,
                            "stock_uom": "Nos",
                            "uom": "Nos",
                            "conversion_factor": 1,
                            "stock_qty": qty,
                            "rate": rate,
                            "amount": qty * rate,
                            "income_account": bill["against_income_account"]
                        }
                    ],

                    "payment_schedule": [
                        {
                            "due_date": bill["due_date"],
                            "invoice_portion": 100,
                            "payment_amount": bill["amount"]
                        }
                    ]
                }

                doc = frappe.get_doc(req)
                doc.flags.ignore_mandatory = True
                doc.name = bill["bill_name"]
                doc.insert(ignore_permissions=True)
                doc.submit()

                tally_response.append({
                    "name": bill["customer"],
                    "tally_object": "Ledger",
                    "message": "Success"
                })

            except Exception as e:

                frappe.log_error(frappe.get_traceback(), "Customer Opening Import")

                tally_response.append({
                    "name": bill.get("customer"),
                    "tally_object": "Ledger",
                    "message": str(e)
                })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }    

@frappe.whitelist()
def supplier_opening():

    payload = json.loads(frappe.request.data or "{}")
    bills = payload.get("data", [])

    tally_response = []

    for b in bills:

        for bill in b.get("bills", []):

            try:

                if frappe.db.exists("Purchase Invoice", bill["bill_name"]):
                    inv = frappe.get_doc("Purchase Invoice", bill["bill_name"])
                    if inv.docstatus == 1:
                        inv.cancel()
                    inv.delete()

                is_return = int(bill.get("is_return", 0))
                qty = -1 if is_return else 1
                rate = abs(bill["amount"])

                req = {
                    "doctype": "Purchase Invoice",
                    "remarks": bill["bill_name"],
                    "supplier": bill["supplier"],
                    "supplier_name": bill["supplier"],
                    "company": bill["company"],
                    "set_posting_time": 1,
                    "posting_date": bill["posting_date"],
                    "due_date": bill["due_date"],
                    "credit_to": bill["credit_to"],
                    "is_opening": "Yes",
                    "is_return": is_return,
                    "disable_rounded_total": 1,
                    "against_expense_account": bill["against_expense_account"],

                    "items": [
                        {
                            "item_name": "Opening Invoice Item",
                            "description": "Opening Invoice Item",
                            "qty": qty,
                            "stock_uom": "Nos",
                            "uom": "Nos",
                            "conversion_factor": 1,
                            "stock_qty": qty,
                            "rate": rate,
                            "amount": qty * rate,
                            "expense_account": bill["against_expense_account"]
                        }
                    ]
                }

                doc = frappe.get_doc(req)
                doc.flags.ignore_mandatory = True
                doc.name = bill["bill_name"]
                doc.insert(ignore_permissions=True)
                doc.submit()

                tally_response.append({
                    "name": bill["supplier"],
                    "tally_object": "Ledger",
                    "message": "Success"
                })

            except Exception as e:

                frappe.log_error(frappe.get_traceback(), "Supplier Opening Import")

                tally_response.append({
                    "name": bill.get("supplier"),
                    "tally_object": "Ledger",
                    "message": str(e)
                })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }    


@frappe.whitelist()
def supplier():

    payload = json.loads(frappe.request.data or "{}")
    suppliers = payload.get("data", [])

    tally_response = []

    for supplier in suppliers:

        supp_code = supplier.get("name") or supplier.get("supplier_name")

        is_exists = frappe.db.exists("Supplier", supp_code)

        if not is_exists:
            try:

                create_account(supplier)

                doc = frappe.get_doc(supplier)
                doc.name = supp_code
                doc.insert(ignore_permissions=True)

                create_contact(supplier)
                create_address(supplier)

                tally_response.append({
                    'name': supp_code,
                    'tally_object': 'Ledger',
                    'message': 'Success'
                })

            except Exception as e:

                frappe.log_error(frappe.get_traceback(), "Supplier Sync Error")

                tally_response.append({
                    'name': supp_code,
                    'tally_object': 'Ledger',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': supp_code,
                'tally_object': 'Ledger',
                'message': 'Already Exists'
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }    


@frappe.whitelist()
def account():

    payload = json.loads(frappe.request.data or "{}")
    accounts = payload.get("data", [])

    tally_response = []

    for account in accounts:

        acc_name = account.get("account_name")

        is_exists = frappe.db.exists("Account", acc_name)

        if not is_exists:
            try:

                doc = frappe.get_doc(account)
                doc.insert(ignore_permissions=True)

                tally_response.append({
                    "name": acc_name,
                    "tally_object": "Ledger",
                    "message": "Success"
                })

            except Exception as e:

                frappe.log_error(frappe.get_traceback(), "Account Sync Error")

                tally_response.append({
                    "name": acc_name,
                    "tally_object": "Ledger",
                    "message": str(e)
                })

        else:
            tally_response.append({
                "name": acc_name,
                "tally_object": "Ledger",
                "message": "Already Exists"
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }    

@frappe.whitelist()
def create_account(customer):

    try:

        doctype = customer.get("doctype")
        company = customer.get("company")

        if doctype == "Customer":
            name = customer.get("customer_name")
            parent_account = f"Accounts Receivable - {frappe.get_cached_value('Company', company, 'abbr')}"
            account_type = "Receivable"

        else:
            name = customer.get("supplier_name")
            parent_account = f"Accounts Payable - {frappe.get_cached_value('Company', company, 'abbr')}"
            account_type = "Payable"

        if frappe.db.exists("Account", name):
            return

        req = {
            "doctype": "Account",
            "company": company,
            "account_name": name,
            "parent_account": parent_account,
            "account_currency": "INR",
            "account_type": account_type
        }

        doc = frappe.get_doc(req)
        doc.insert(ignore_permissions=True)

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Create Account Error")


@frappe.whitelist()
def create_contact(customer):

    try:

        doctype = customer.get("doctype")

        cust_name = customer.get("customer_name") or customer.get("supplier_name")
        contact_name = customer.get("ledgercontact")

        if not contact_name:
            return

        if frappe.db.exists("Contact", {"first_name": contact_name}):
            return

        req = {
            "doctype": "Contact",
            "first_name": contact_name,
            "status": "Passive",
            "is_primary_contact": 1,
            "is_billing_contact": 1
        }

        if customer.get("email"):
            req["email_ids"] = [{
                "email_id": customer["email"],
                "is_primary": 1
            }]

        if customer.get("ledgermobile"):
            req["phone_nos"] = [{
                "phone": customer["ledgermobile"],
                "is_primary_phone": 1,
                "is_primary_mobile_no": 1
            }]

        req["links"] = [{
            "link_doctype": doctype,
            "link_name": cust_name,
            "link_title": cust_name
        }]

        doc = frappe.get_doc(req)
        doc.insert(ignore_permissions=True)

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Create Contact Error")

@frappe.whitelist()
def create_address(customer):

    try:

        doctype = customer.get("doctype")

        cus_name = (
            customer.get("customer_name")
            or customer.get("supplier_name")
            or customer.get("customer_code")
        )

        if not cus_name:
            return

        address_name = f"{cus_name}-Billing"

        if frappe.db.exists("Address", address_name):
            return

        address1 = customer.get("address1", "")
        address2 = customer.get("address2", "")
        address3 = customer.get("address3", "")
        address4 = customer.get("address4", "")

        req = {
            "doctype": "Address",
            "address_title": cus_name,
            "address_type": "Billing",
            "address_line1": " ".join(filter(None, [address1, address2])),
            "address_line2": " ".join(filter(None, [address3, address4])),
            "city": customer.get("city"),
            "state": customer.get("state"),
            "country": customer.get("country"),
            "pincode": customer.get("pincode"),
            "gstin": customer.get("partygstin"),
            "gst_state": customer.get("state"),
            "gst_state_number": customer.get("state_code"),
            "tax_category": customer.get("tax_category"),
            "is_primary_address": 1,
            "is_shipping_address": 1,
            "links": [
                {
                    "link_doctype": doctype,
                    "link_name": cus_name,
                    "link_title": cus_name
                }
            ]
        }

        doc = frappe.get_doc(req)
        doc.insert(ignore_permissions=True)

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Create Address Error")

@frappe.whitelist()
def uom():

    payload = json.loads(frappe.request.data or "{}")
    uoms = payload.get("data", [])

    tally_response = []

    for uom in uoms:

        uom_name = uom.get("uom_name")

        if not uom_name:
            continue

        uom_exists = frappe.db.exists("UOM", uom_name)

        if not uom_exists:
            try:

                doc = frappe.get_doc({
                    "doctype": "UOM",
                    "uom_name": uom_name
                })

                doc.insert(ignore_permissions=True)

                tally_response.append({
                    "name": uom_name,
                    "tally_object": "Unit",
                    "message": "Success"
                })

            except Exception as e:

                frappe.log_error(frappe.get_traceback(), "UOM Sync Error")

                tally_response.append({
                    "name": uom_name,
                    "tally_object": "Unit",
                    "message": str(e)
                })

        else:
            tally_response.append({
                "name": uom_name,
                "tally_object": "Unit",
                "message": "Already Exists"
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }


@frappe.whitelist()
def item():

    payload = json.loads(frappe.request.data or "{}")
    items = payload.get("data", [])

    tally_response = []

    for item in items:

        try:

            if item.get("gst_hsn_code"):
                create_hsn(item)

            item_name = item.get("item_name")

            if not item_name:
                continue

            item_exists = frappe.db.exists("Item", item_name)

            if not item_exists:

                doc = frappe.get_doc(item)
                doc.insert(ignore_permissions=True)

                tally_response.append({
                    "name": item_name,
                    "tally_object": "Stock Item",
                    "message": "Success"
                })

            else:

                tally_response.append({
                    "name": item_name,
                    "tally_object": "Stock Item",
                    "message": "Already Exists"
                })

        except Exception as e:

            frappe.log_error(frappe.get_traceback(), "Item Sync Error")

            tally_response.append({
                "name": item.get("item_name"),
                "tally_object": "Stock Item",
                "message": str(e)
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }

@frappe.whitelist()
def create_hsn(item):

    try:

        hsn = item.get("gst_hsn_code")

        if not hsn:
            return

        if not frappe.db.exists("GST HSN Code", hsn):

            req = {
                "doctype": "GST HSN Code",
                "hsn_code": hsn
            }

            doc = frappe.get_doc(req)
            doc.insert(ignore_permissions=True)

    except Exception:
        frappe.log_error(frappe.get_traceback(), "HSN Creation Error")


@frappe.whitelist()
def voucher():

    payload = json.loads(frappe.request.data or "{}")
    sales = payload.get("data", [])

    tally_response = []

    for sale in sales:

        try:

            doctype = sale.get("doctype")
            docname = sale.get("webstatus_docname")

            if not doctype:
                continue

            if docname == "NA":
                docname = None
                sale["webstatus_docname"] = None

            sales_exists = False

            if docname:
                sales_exists = frappe.db.exists(doctype, docname)

            if not sales_exists:

                doc = frappe.get_doc(sale)

                if sale.get("tally_voucherno"):
                    doc.name = sale["tally_voucherno"]

                doc.insert(ignore_permissions=True)

                # Optional: submit document
                # doc.submit()

                tally_response.append({
                    "name": sale.get("tally_masterid"),
                    "docname": doc.name,
                    "tally_object": "voucher",
                    "message": "Success"
                })

            else:

                tally_response.append({
                    "name": sale.get("tally_masterid"),
                    "docname": docname,
                    "tally_object": "voucher",
                    "message": "Already Exists"
                })

        except Exception as e:

            frappe.log_error(frappe.get_traceback(), "Voucher Sync Error")

            tally_response.append({
                "name": sale.get("tally_masterid"),
                "tally_object": "voucher",
                "message": str(e)
            })

    frappe.db.commit()

    return {
        "status": True,
        "data": tally_response
    }

@frappe.whitelist()
def stock_opening():
    payload = json.loads(frappe.request.data)
    stocks = payload['data']

    tally_response = []

    for stock in stocks:
        try:
            docname = stock.get("name")

            if frappe.db.exists("Stock Reconciliation", docname):
                doc = frappe.get_doc("Stock Reconciliation", docname)
                doc.cancel()
                doc.delete()

            req = {
                "doctype": "Stock Reconciliation",
                "company": stock['company'],
                "posting_date": stock['posting_date'],
                "set_posting_time": 1,
                "items": [
                    {
                        "item_code": stock['item_code'],
                        "warehouse": stock['warehouse'],
                        "qty": stock['qty'],
                        "valuation_rate": stock['rate']
                    }
                ]
            }

            doc = frappe.get_doc(req)
            doc.insert(set_name=docname)
            doc.submit()

            tally_response.append({
                'name': stock['item_code'],
                'tally_object': 'Stock Opening',
                'message': 'Success'
            })

        except Exception as e:
            tally_response.append({
                'name': stock['item_code'],
                'tally_object': 'Stock Opening',
                'message': str(e)
            })

    return {"status": True, 'data': tally_response}

@frappe.whitelist()
def stock_entry():
    payload = json.loads(frappe.request.data)
    entries = payload['data']

    tally_response = []

    for entry in entries:
        try:
            if frappe.db.exists("Stock Entry", entry['name']):
                doc = frappe.get_doc("Stock Entry", entry['name'])
                doc.cancel()
                doc.delete()

            req = {
                "doctype": "Stock Entry",
                "stock_entry_type": entry['stock_entry_type'],
                "company": entry['company'],
                "posting_date": entry['posting_date'],
                "items": entry['items']
            }

            doc = frappe.get_doc(req)
            doc.insert(set_name=entry['name'])
            doc.submit()

            tally_response.append({
                'name': entry['name'],
                'tally_object': 'Stock Journal',
                'message': 'Success'
            })

        except Exception as e:
            tally_response.append({
                'name': entry['name'],
                'tally_object': 'Stock Journal',
                'message': str(e)
            })

    return {"status": True, 'data': tally_response}


@frappe.whitelist()
def item_price():
    payload = json.loads(frappe.request.data)
    prices = payload['data']

    tally_response = []

    for price in prices:

        is_exists = frappe.db.exists(
            "Item Price",
            {"item_code": price['item_code'], "price_list": price['price_list']}
        )

        if not is_exists:
            try:

                doc = frappe.get_doc({
                    "doctype": "Item Price",
                    "item_code": price['item_code'],
                    "price_list": price['price_list'],
                    "price_list_rate": price['rate'],
                    "currency": "INR"
                })

                doc.insert()

                tally_response.append({
                    'name': price['item_code'],
                    'tally_object': 'Price List',
                    'message': 'Success'
                })

            except Exception as e:
                tally_response.append({
                    'name': price['item_code'],
                    'tally_object': 'Price List',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': price['item_code'],
                'tally_object': 'Price List',
                'message': 'Already Exists'
            })

    return {"status": True, 'data': tally_response}

@frappe.whitelist()
def territory():
    payload = json.loads(frappe.request.data)
    territories = payload['data']

    tally_response = []

    for territory in territories:

        is_exists = frappe.db.exists("Territory", territory['territory_name'])

        if not is_exists:
            try:

                doc = frappe.get_doc({
                    "doctype": "Territory",
                    "territory_name": territory['territory_name'],
                    "parent_territory": territory['parent_territory'],
                    "is_group": territory['is_group']
                })

                doc.insert()

                tally_response.append({
                    'name': territory['territory_name'],
                    'tally_object': 'Territory',
                    'message': 'Success'
                })

            except Exception as e:
                tally_response.append({
                    'name': territory['territory_name'],
                    'tally_object': 'Territory',
                    'message': str(e)
                })

        else:
            tally_response.append({
                'name': territory['territory_name'],
                'tally_object': 'Territory',
                'message': 'Already Exists'
            })

    return {"status": True, 'data': tally_response}