# Business errors raised by services. They carry no HTTP details; the routers translate them into status codes.
class PatientNotFoundError(Exception):
    pass


class MedicationNotFoundError(Exception):
    pass


class DuplicateNationalIdError(Exception):
    pass


class NothingToUpdateError(Exception):
    pass
