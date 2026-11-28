"""Worked solutions for the three homework problems, and every line their runs print."""

import io

import pytest
from printed import by

from dev.kaldiroglu.template_method.hw import call_center, onboarding, record_file
from dev.kaldiroglu.template_method.hw.call_center import (
    AnkaraCallCenter,
    CallImport,
    CallRecord,
    IstanbulCallCenter,
    IzmirCallCenter,
    Recording,
)
from dev.kaldiroglu.template_method.hw.onboarding import ContractorOnboarding, EmployeeOnboarding
from dev.kaldiroglu.template_method.hw.record_file import Customer, CustomerFileReader


class TestThreeCallCenters:
    """homework 1: three call centers, one import, and a verification no call center can skip"""

    def test_istanbul_stores_everything(self) -> None:
        """a call center whose audio matches stores every metadata and audio record"""
        istanbul = IstanbulCallCenter()
        istanbul.run()

        assert istanbul.stored == ("metadata IST-1", "metadata IST-2", "audio IST-1",
                                   "audio IST-2")
        assert istanbul.rejected == ()

    def test_ankara_short_recording_is_rejected(self) -> None:
        """a recording that is too short is rejected by the verification step"""
        ankara = AnkaraCallCenter()
        ankara.run()

        assert ankara.rejected == ("ANK-2",)
        assert ankara.stored == ("metadata ANK-1", "metadata ANK-2", "audio ANK-1")

    def test_izmir_has_no_calls(self) -> None:
        """a call center with no calls stores nothing"""
        izmir = IzmirCallCenter()
        izmir.run()

        assert izmir.stored == ()

    def test_verification_cannot_be_skipped(self) -> None:
        """run is marked final and the verification is private, so a call center that writes
        its own __verify does not replace it
        """
        assert getattr(CallImport.run, "__final__", False) is True
        assert "_CallImport__verify" in vars(CallImport)
        assert not hasattr(CallImport, "verify")

        class Skips(CallImport):
            def _retrieve_metadata(self) -> list[CallRecord]:
                return [CallRecord("X-1", 60)]

            def _retrieve_audio(self, record: CallRecord) -> Recording:
                return Recording(record.id, 1)

            def __verify(self, record: CallRecord, audio: Recording | None) -> bool:
                return True

        skips = Skips()
        skips.run()

        assert skips.rejected == ("X-1",)

    def test_the_call_center_run(self) -> None:
        """the hw-callcenter run prints what each call center stored and rejected"""
        assert by(call_center.import_three_call_centers) == [
            "IstanbulCallCenter: stored [metadata IST-1, metadata IST-2, audio IST-1, "
            "audio IST-2], rejected []",
            "AnkaraCallCenter: stored [metadata ANK-1, metadata ANK-2, audio ANK-1], "
            "rejected [ANK-2]",
            "IzmirCallCenter: stored [], rejected []",
        ]


class TestFirstDay:
    """homework 2: the first day of an employee and of a contractor"""

    def test_the_equipment_hook(self) -> None:
        """the equipment hook gives an employee a laptop, and a contractor overrides it"""
        assert EmployeeOnboarding().start("Elif") == [
            "e-mail for Elif", "payroll for Elif", "laptop for Elif", "mentor for Elif",
            "welcome message to Elif"]
        assert ContractorOnboarding().start("Mert") == [
            "e-mail for Mert", "mentor for Mert", "welcome message to Mert"]

    def test_the_onboarding_run(self) -> None:
        """the hw-onboarding run prints both first days"""
        assert by(onboarding.two_first_days) == [
            "Employee Elif:   [e-mail for Elif, payroll for Elif, laptop for Elif, "
            "mentor for Elif, welcome message to Elif]",
            "Contractor Mert: [e-mail for Mert, mentor for Mert, welcome message to Mert]",
        ]


class TestRecordFile:
    """homework 3: a file of records, closed even when a line is bad"""

    def test_reads_every_line(self) -> None:
        """the record reader turns each line into a record and skips blank lines"""
        customers = CustomerFileReader().read_all(
            io.StringIO("Ayse;Istanbul\n\nDeniz ; Izmir\n"))

        assert customers == [Customer("Ayse", "Istanbul"), Customer("Deniz", "Izmir")]

    def test_the_file_is_closed_when_parsing_fails(self) -> None:
        """the file is closed even when a line fails to parse"""
        source = io.StringIO("Ayse;Istanbul\nnot a customer\n")

        with pytest.raises(ValueError, match="not a customer: not a customer"):
            CustomerFileReader().read_all(source)
        assert source.closed

    def test_the_record_file_run(self) -> None:
        """the hw-recordfile run prints the customers, the bad line, and that the file closed"""
        assert by(record_file.read_two_files) == [
            "Customers: [Customer(name='Ayse', city='Istanbul'), "
            "Customer(name='Deniz', city='Izmir')]",
            "Bad line: not a customer: not a customer",
            "Reader closed after the bad line: True",
        ]
