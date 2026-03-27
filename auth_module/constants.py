
ROLE_LIST = [
    "IT",
    "ADMIN",
    "ACCOUNTANT",
    "SALES",
    "STAFF"
]

GENDER_CHOICES = (
   ( "MALE","MALE"),
    ("FEMALE","FEMALE"),
    ("OTHER","OTHER"),
)


PERMISSION_MODULES=[
    "user","account","sales"
]
PERMISSION_ACL={
    "create":False,
    "read":False,
    "update":False,
    "delete":False,
}