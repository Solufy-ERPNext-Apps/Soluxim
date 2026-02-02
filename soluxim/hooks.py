app_name = "soluxim"
app_title = "Soluxim"
app_publisher = "Dhruvi Soliya"
app_description = "Soluxim"
app_email = "dhruvi@solufy.in"
app_license = "mit"

# Apps
# ------------------

after_migrate = "soluxim.migrate.after_migrate"
# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "soluxim",
# 		"logo": "/assets/soluxim/logo.png",
# 		"title": "Soluxim",
# 		"route": "/soluxim",
# 		"has_permission": "soluxim.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/soluxim/css/soluxim.css"
app_include_js = "public/js/transaction.js"

# include js, css files in header of web template
# web_include_css = "/assets/soluxim/css/soluxim.css"
# web_include_js = "/assets/soluxim/js/soluxim.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "soluxim/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"Sales Invoice" : "soluxim/customization/sales_invoice/sales_invoice.js"}

# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "soluxim/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "soluxim.utils.jinja_methods",
# 	"filters": "soluxim.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "soluxim.install.before_install"
# after_install = "soluxim.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "soluxim.uninstall.before_uninstall"
# after_uninstall = "soluxim.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "soluxim.utils.before_app_install"
# after_app_install = "soluxim.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "soluxim.utils.before_app_uninstall"
# after_app_uninstall = "soluxim.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "soluxim.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
#     "Sales Invoice": {
#         "on_submit": "soluxim.soluxim.customization.sales_invoice.sales_invoice.create_journal_entry",
#         "validate": [
#             "soluxim.soluxim.customization.sales_invoice.sales_invoice.calculate_grossweight_tareweight_packages",
#             "soluxim.soluxim.customization.sales_invoice.sales_invoice.calculate_freight_insurance_fob_value_duty_drawback_roadtep",
#             "soluxim.soluxim.customization.sales_invoice.sales_invoice.set_income_account_based_on_gst_category" 
#             # "soluxim.soluxim.customization.sales_invoice.sales_invoice.setpayment_schedule"
#         ],
#         "on_cancel": "soluxim.soluxim.customization.sales_invoice.sales_invoice.cancel_linked_jvs",
#         "on_update": "soluxim.soluxim.customization.sales_invoice.sales_invoice.set_income_account_based_on_gst_category"
#     }
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"soluxim.tasks.all"
# 	],
# 	"daily": [
# 		"soluxim.tasks.daily"
# 	],
# 	"hourly": [
# 		"soluxim.tasks.hourly"
# 	],
# 	"weekly": [
# 		"soluxim.tasks.weekly"
# 	],
# 	"monthly": [
# 		"soluxim.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "soluxim.install.before_tests"

# Overriding Methods
# ------------------------------
#

#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "soluxim.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["soluxim.utils.before_request"]
# after_request = ["soluxim.utils.after_request"]

# Job Events
# ----------
# before_job = ["soluxim.utils.before_job"]
# after_job = ["soluxim.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"soluxim.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }






