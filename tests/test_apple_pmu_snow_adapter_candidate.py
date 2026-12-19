"""Regression guards for the non-active ApplePMU Snow adapter candidate."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DONOR = ROOT / "historical/donors/ApplePMU-xnu-1.1"
CANDIDATE = ROOT / "historical/reconstructions/ApplePMU-snow-adapter"
EXPECTED_TREE = "585656dd379188d7217183a450b610ddca84c716"

DELIBERATE_DELTAS = {
    "IOPMUPwrController.cpp",
    "IOPMUPwrController.h",
    "pmu.cpp",
    "pmupriv.h",
    "pmumisc.h",
}
DONOR_CODE_FILES = {
    "IOPMUADBController.cpp",
    "IOPMUADBController.h",
    "IOPMUNVRAMController.cpp",
    "IOPMUNVRAMController.h",
    "IOPMUPwrController.cpp",
    "IOPMUPwrController.h",
    "IOPMURTCController.cpp",
    "IOPMURTCController.h",
    "pmu.cpp",
    "pmu.h",
    "pmumisc.h",
    "pmupriv.h",
    "pmutables.h",
}


class ApplePMUSnowAdapterCandidateTests(unittest.TestCase):
    def test_candidate_tree_identity(self):
        tree = subprocess.check_output(
            [
                "git",
                "rev-parse",
                "HEAD:historical/reconstructions/ApplePMU-snow-adapter",
            ],
            cwd=str(ROOT),
            universal_newlines=True,
        ).strip()
        self.assertEqual(tree, EXPECTED_TREE)

    def test_candidate_is_not_an_active_powerpc_provider(self):
        self.assertFalse((ROOT / "src/powerpc/ApplePMU").exists())
        self.assertFalse((ROOT / "src/powerpc/ApplePMU-snow-adapter").exists())
        self.assertTrue(CANDIDATE.is_dir())

        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        self.assertFalse(manifest["status"]["active_provider"])
        self.assertFalse(manifest["status"]["build_input"])
        self.assertFalse(manifest["status"]["compilation_claimed"])
        self.assertFalse(manifest["status"]["runtime_claimed"])

    def test_only_five_donor_code_files_are_deliberately_changed(self):
        for name in sorted(DONOR_CODE_FILES - DELIBERATE_DELTAS):
            self.assertEqual(
                (CANDIDATE / name).read_bytes(),
                (DONOR / name).read_bytes(),
                name,
            )

        for name in DELIBERATE_DELTAS:
            self.assertNotEqual(
                (CANDIDATE / name).read_bytes(),
                (DONOR / name).read_bytes(),
                name,
            )

    def test_later_provider_component_split_is_preserved(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        header = (CANDIDATE / "pmupriv.h").read_text(encoding="latin-1")
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())

        self.assertNotIn('#include "IOPMUADBController.h"', source)
        self.assertNotIn('#include "IOPMUNVRAMController.h"', source)
        self.assertNotIn("new IOPMUADBController", source)
        self.assertNotIn("new IOPMUNVRAMController", source)
        self.assertNotIn("ourADBinterface", header)
        self.assertNotIn("ourNVRAMinterface", header)
        self.assertIn("ourRTCinterface = new IOPMURTCController", source)

        layout = manifest["later_provider_layout"]
        personality = layout["apple_personality"]
        self.assertEqual(personality["IOClass"], "ApplePMU")
        self.assertEqual(personality["IOProviderClass"], "AppleVIADevice")
        self.assertEqual(personality["IONameMatch"], "pmu")

        split = manifest["provider_component_split"]
        self.assertIn("IOPMUADBController.cpp", split["external_adb_provider"])
        self.assertIn("disables IOPMUNVRAMController", split["nvram_boundary"])

        external_adb = (
            ROOT
            / "src/releases/10.5.8/IOADBFamily-6"
            / "platform/drvApplePMU/IOPMUADBController.cpp"
        ).read_text(encoding="latin-1")
        self.assertIn('serviceMatching("ApplePMU")', external_adb)
        self.assertIn('"registerForPMUInterrupts"', external_adb)
        self.assertIn('"sendMiscCommand"', external_adb)

    def test_snow_pmu_power_source_candidate_is_bounded(self):
        source = (
            CANDIDATE / "IOPMUPowerSource.cpp"
        ).read_text(encoding="latin-1")
        header = (
            CANDIDATE / "IOPMUPowerSource.h"
        ).read_text(encoding="latin-1")
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())

        self.assertIn(
            "class ApplePMUPowerSource : public IOPMPowerSource",
            header,
        )
        self.assertNotIn(
            "class IOPMUPowerSource : public IOPMPowerSource",
            header,
        )
        self.assertIn("super::init()", source)
        self.assertIn("sendMiscCommand(kPMUGetSOB", source)
        self.assertIn("length < 6", source)
        self.assertIn("length < 10", source)
        self.assertIn("case 3:", source)
        self.assertIn("case 4:", source)
        self.assertIn("case 5:", source)
        self.assertIn("(SInt8)batteryInfo[4]", source)
        self.assertIn("(SInt16)", source)

        for setter in (
            "setExternalConnected",
            "setBatteryInstalled",
            "setIsCharging",
            "setAtWarnLevel",
            "setAtCriticalLevel",
            "setCurrentCapacity",
            "setMaxCapacity",
            "setTimeRemaining",
            "setAmperage",
            "setVoltage",
            "setLegacyIOBatteryInfo",
        ):
            self.assertIn(setter, source)

        self.assertIn("super::updateStatus()", source)
        self.assertNotIn("setExternalChargeCapable(", source)

        provider = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        self.assertNotIn("new IOPMUPowerSource", provider)

        power = manifest["pmu_power_source_reconstruction"]
        self.assertIn(
            "SMBusHighCharge bit is not mapped",
            power["deliberately_not_inferred"][0],
        )
        self.assertEqual(
            power["status"],
            "source candidate; ApplePMUPowerSource is constructed by the non-active reconstructed IOPMUPwrController, while ApplePMU remains outside active source",
        )

    def test_snow_power_controller_wires_bounded_source_lifecycle(self):
        controller = (
            CANDIDATE / "IOPMUPwrController.cpp"
        ).read_text(encoding="latin-1")
        controller_h = (
            CANDIDATE / "IOPMUPwrController.h"
        ).read_text(encoding="latin-1")
        provider = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        provider_h = (CANDIDATE / "pmupriv.h").read_text(encoding="latin-1")
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())

        self.assertIn(
            "class IOPMUPwrController : public IOService",
            controller_h,
        )
        self.assertIn("fPlatform->numBatteriesSupported()", controller)
        self.assertIn("if (count > 2)", controller)
        self.assertIn("new ApplePMUPowerSource", controller)
        create_sources = controller[
            controller.index("IOPMUPwrController::createPowerSources"):
            controller.index("IOPMUPwrController::destroyPowerSources")
        ]
        destroy_sources = controller[
            controller.index("IOPMUPwrController::destroyPowerSources"):
            controller.index("IOPMUPwrController::createDeferredRefresh")
        ]
        self.assertIn("ApplePMUPowerSource *source;", create_sources)
        self.assertIn("IOPMPowerSource *source;", destroy_sources)
        self.assertNotIn("new ApplePMUPowerSource;;", controller)
        self.assertIn("source->attach(this)", controller)
        self.assertIn("source->start(this)", controller)
        self.assertIn("source->registerService(0)", controller)
        self.assertIn("registerForPMUInterrupts(kPMUenvironmentInt", controller)
        self.assertIn("deRegisterClient(this, kPMUenvironmentInt)", controller)
        self.assertIn("sendMiscCommand(kPMUreadExtSwitches", controller)
        self.assertIn('"AppleExtSwitchBootState"', controller)

        for event in (
            "kClamshellClosedEventMask",
            "kACPlugEventMask",
            "kFrontPanelButtonEventMask",
            "kBatteryStatusEventMask",
        ):
            self.assertIn(event, controller)

        for accessor in (
            "batteryInstalled()",
            "externalConnected()",
            "capacityPercentRemaining()",
        ):
            self.assertIn(accessor, controller)

        self.assertIn("IOWorkLoop *fDeferredWorkLoop", controller_h)
        self.assertIn("IOTimerEventSource *fPowerUpdateTimer", controller_h)
        self.assertIn("IOWorkLoop::workLoop()", controller)
        self.assertIn(
            "IOTimerEventSource::timerEventSource(this, powerUpdateTimerFired)",
            controller,
        )
        self.assertIn("fPowerUpdateTimer->setTimeoutMS(1)", controller)

        handler = controller[
            controller.index("IOPMUPwrController::handleEnvInterrupt"):
            controller.index("IOPMUPwrController::getInitialSwitchState")
        ]
        self.assertIn("kIOPMClamshellClosed", handler)
        self.assertIn("kIOPMClamshellOpened", handler)
        self.assertIn("kIOPMPowerButton", handler)
        self.assertIn("schedulePowerSourceRefresh()", handler)
        self.assertNotIn("updatePowerSources()", handler)
        self.assertNotIn("kIOPMSleepNow", handler)

        deferred = controller[
            controller.index("IOPMUPwrController::powerUpdateTimerFired"):
            controller.index("IOPMUPwrController::updatePowerSources")
        ]
        self.assertIn("controller->updatePowerSources()", deferred)
        self.assertIn("kIOPMPowerEmergency", deferred)

        availability = controller[
            controller.index("IOPMUPwrController::powerAvailable"):
            controller.index("IOPMUPwrController::powerCallback")
        ]
        self.assertNotIn("updatePowerSources()", availability)

        self.assertIn('#include "IOPMUPwrController.h"', provider)
        self.assertIn("ourPwrinterface = new IOPMUPwrController", provider)
        self.assertIn("ourPwrinterface->attach(this)", provider)
        self.assertIn("ourPwrinterface->start(this)", provider)
        self.assertIn("IOPMUPwrController *\tourPwrinterface;", provider_h)

        split = manifest["provider_component_split"]
        self.assertIn(
            "IOPMUPwrController.cpp",
            split["current_candidate_provider_side"],
        )
        self.assertNotIn(
            "later IOPMUPwrController-compatible environment/power-source lifecycle",
            split["unresolved_provider_side"],
        )
        self.assertNotIn(
            "wiring reconstructed IOPMUPowerSource instances from the provider controller",
            split["unresolved_provider_side"],
        )
        self.assertEqual(split["unresolved_provider_side"], [])

        authority = manifest["snow_power_controller_authority"]
        self.assertIn(
            "behavioral evidence only",
            authority["openpmu_behavioral_evidence"]["role"],
        )

    def test_later_service_identity_and_platform_functions_are_present(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        self.assertIn('publishResource( "IOPMU", this )', source)

        for function in (
            "sendMiscCommand",
            "registerForPMUInterrupts",
            "deRegisterClient",
            "sleepNow",
            "setSpeedNow",
            "cpuReset",
            "prepareForSleep",
            "recoverFromSleep",
        ):
            self.assertIn(f'functionName->isEqualTo("{function}")', source)

    def test_interrupt_mask_is_separate_from_client_payload(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        self.assertIn(
            "pmu->dispatchPMUInterrupts(pmu->interruptState[0]",
            source,
        )
        self.assertIn("(UInt32)(pmu->charCountR - 1)", source)
        self.assertIn("&(pmu->interruptState[1])", source)

        apple_i2c = (
            ROOT / "src/powerpc/AppleI2C-400.0.3/PPCI2CInterface.cpp"
        ).read_text(encoding="latin-1")
        self.assertIn(
            "handlePMUi2cInterrupt(IOService *client, UInt8 interruptMask, "
            "UInt32 length, UInt8 *buffer)",
            apple_i2c,
        )
        self.assertIn("UInt8 myTypeInfo = buffer[0];", apple_i2c)

    def test_registered_later_interrupt_masks_reach_pmu_hardware(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        header = (CANDIDATE / "pmupriv.h").read_text(encoding="latin-1")
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())

        self.assertIn("updatePMUInterruptMask ( void )", header)
        start = source.index("IOReturn ApplePMU::updatePMUInterruptMask")
        end = source.index("void ApplePMU::removeAllPMUClients", start)
        update = source[start:end]
        for baseline in (
            "kPMUMD2Int",
            "kPMUbrightnessInt",
            "kPMUADBint",
            "kPMUoneSecInt",
        ):
            self.assertIn(baseline, update)
        self.assertIn("interruptMask |= client->interruptMask", update)
        self.assertIn("sendMiscCommand(kPMUSetModem1SecInt", update)

        registration = source[
            source.index("bool ApplePMU::registerForPMUInterrupts"):
            source.index("bool ApplePMU::deRegisterClient")
        ]
        deregistration = source[
            source.index("bool ApplePMU::deRegisterClient"):
            source.index("IOReturn ApplePMU::updatePMUInterruptMask")
        ]
        self.assertIn("updatePMUInterruptMask()", registration)
        self.assertIn("updatePMUInterruptMask()", deregistration)

        apple_i2c = (
            ROOT / "src/powerpc/AppleI2C-400.0.3/PPCI2CInterface.cpp"
        ).read_text(encoding="latin-1")
        pccard = (
            ROOT
            / "src/powerpc/IOPCCardFamily-48/pmueject/ApplePMUPCCardEject.cpp"
        ).read_text(encoding="latin-1")
        adb = (
            ROOT
            / "src/powerpc/IOADBFamily-6/platform/drvApplePMU"
            / "IOPMUADBController.cpp"
        ).read_text(encoding="latin-1")
        self.assertIn("(void*)0x01", apple_i2c)
        self.assertIn("#define kPMUpcmcia\t0x04", pccard)
        self.assertIn("kPMUADBint | kPMUenvironmentInt", adb)

        boundary = manifest["interrupt_enable_reconstruction"]
        self.assertIn(
            "historical baseline",
            boundary["implementation"],
        )
        self.assertIn(
            "G3-era one-second environment polling",
            boundary["deliberate_boundary"],
        )

    def test_client_callbacks_are_made_outside_the_registration_lock(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        start = source.index("void ApplePMU::dispatchPMUInterrupts")
        end = source.index("// buttonInput", start)
        dispatch = source[start:end]

        unlock = dispatch.rindex("IOLockUnlock(pmuClientLock)")
        callback = dispatch.index("(*dispatchList[index].callback)")
        self.assertLess(unlock, callback)
        self.assertIn("dispatchList[dispatchCount].client->retain()", dispatch)
        self.assertIn("dispatchList[index].client->release()", dispatch)

    def test_sleep_reset_and_speed_packets_match_recovered_contract(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        misc = (CANDIDATE / "pmumisc.h").read_text(encoding="latin-1")

        self.assertIn("UInt8 sleepSignature[4] = { 'M', 'A', 'T', 'T' };", source)
        self.assertIn("sendMiscCommand(kPMUsleepReq", source)
        self.assertIn("reply != kPMUsleepAck", source)

        self.assertIn("kPMUcpuSpeed", misc)
        self.assertIn("= 0x7D", misc)
        self.assertIn("UInt8 speedCommand[5] = { 'W', 'O', 'O', 'F', 0 };", source)
        self.assertIn("speedCommand[4] = (UInt8)lowSpeed;", source)
        self.assertIn("sendMiscCommand(kPMUcpuSpeed", source)

        self.assertIn(
            "sendMiscCommand(kPMUresetCPU, 0, NULL, &replyLength, NULL)",
            source,
        )

    def test_apple_cpu_caller_defines_speed_selector_and_transition_split(self):
        risc2 = (
            ROOT / "src/powerpc/AppleMacRISC2PE-187.0.5/MacRISC2CPU.cpp"
        ).read_text(encoding="latin-1")
        root_domain = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/Kernel/IOPMrootDomain.cpp"
        ).read_text(encoding="latin-1")
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")

        self.assertIn("newLevel == 0 => run fast", risc2)
        self.assertIn("newLevel == 1 => run slow", risc2)
        self.assertIn(
            'pmu->callPlatformFunction("setSpeedNow", false, '
            "(void *)currentProcessorSpeed",
            risc2,
        )
        self.assertIn("ml_ppc_sleep();", risc2)

        self.assertIn('"prepareForSleep"', root_domain)
        self.assertIn("getPlatform()->sleepKernel();", root_domain)
        self.assertIn('"recoverFromSleep"', root_domain)

        prepare = source[source.index("IOReturn ApplePMU::prepareForSleep"):
                         source.index("IOReturn ApplePMU::recoverFromSleep")]
        recover = source[source.index("IOReturn ApplePMU::recoverFromSleep"):
                         source.index("IOReturn ApplePMU::callPlatformFunction")]
        self.assertIn("DisablePMUInterrupt()", prepare)
        self.assertIn("EnablePMUInterrupt()", recover)
        self.assertNotIn("ml_ppc_sleep", source)

    def test_historical_command_table_accepts_variable_0x7d_payload(self):
        table = (CANDIDATE / "pmutables.h").read_text(encoding="latin-1")
        segment = table[table.index("// 0x70 - 0x7F"):
                        table.index("// 0x80 - 0x8F")]
        # 0x7A..0x7D are four variable-length entries; 0x7D is the last.
        self.assertIn("-1,-1,-1,-1", segment)
        self.assertIn("4,", segment)
        self.assertIn("// 0x7E Enter Shutdown Mode", segment)
        self.assertIn("// 0x7F Enter Sleep Mode", segment)

    def test_snow_userclient_cookie_and_privilege_match_apple_authority(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        userclient = (
            CANDIDATE / "ApplePMUUserClient.cpp"
        ).read_text(encoding="latin-1")
        apple_cuda = (
            ROOT / "src/powerpc/AppleCuda-110.0.2/AppleCuda.cpp"
        ).read_text(encoding="latin-1")

        for text in (source, apple_cuda):
            self.assertIn("0x0101BEEF", text)
            self.assertIn('clientHasPrivilege(securityToken, "root")', text)

        self.assertIn("ApplePMUUserClient::withTask", source)
        self.assertIn("ApplePMUUserClient::setProperties", userclient)

    def test_snow_scheduler_programs_distinct_wake_and_startup_timers(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        header = (CANDIDATE / "pmupriv.h").read_text(encoding="latin-1")
        misc = (CANDIDATE / "pmumisc.h").read_text(encoding="latin-1")
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text(encoding="utf-8"))

        self.assertIn("kIOPMSettingAutoWakeSecondsKey", source)
        self.assertIn("kIOPMSettingAutoPowerSecondsKey", source)
        self.assertIn("gPMAutoWakeSymbol", source)
        self.assertIn("gPMAutoPowerSymbol", source)
        self.assertIn("setWakeTime(UInt32 secondsFromNow)", source)
        self.assertIn("setPowerOnTime(UInt32 secondsFromNow)", source)
        self.assertIn("setWakeTime(UInt32 secondsFromNow)", header)
        self.assertIn("setPowerOnTime(UInt32 secondsFromNow)", header)

        self.assertIn("PMU_PE_read_write_time_of_day(kPEReadTOD, &currentTime)", source)
        self.assertGreaterEqual(source.count("0xFFFFFFFFU - current"), 2)

        for shift in ("wakeTime >> 24", "wakeTime >> 16", "wakeTime >> 8"):
            self.assertIn(shift, source)
        self.assertIn("sendMiscCommand(kPMUtimerSet", source)
        self.assertIn("sendMiscCommand(kPMUtimerDisable", source)

        self.assertIn("kPMUstartupTimer", misc)
        self.assertIn("= 0x8E", misc)
        self.assertIn("kPMUsetStartupTime", misc)
        self.assertIn("kPMUgetStartupTime", misc)
        self.assertIn("kPMUdisableStartupTime", misc)
        for shift in ("powerTime >> 24", "powerTime >> 16", "powerTime >> 8"):
            self.assertIn(shift, source)
        self.assertIn("sendMiscCommand(kPMUstartupTimer, sizeof(command)", source)
        self.assertIn("command[0] = kPMUdisableStartupTime", source)
        self.assertIn("sendMiscCommand(kPMUstartupTimer, 1, command", source)

        compatibility = manifest["userclient_compatibility"]
        self.assertIn(
            "root-domain AutoPowerSeconds callback",
            compatibility["implemented"],
        )
        self.assertNotIn(
            "root-domain AutoPowerSeconds hardware callback",
            compatibility["deliberately_unimplemented"],
        )
        self.assertEqual(
            manifest["provider_component_split"]["unresolved_provider_side"],
            [],
        )
        self.assertNotIn(
            "scheduled power-on/startup-timer wire mapping",
            manifest["pmu_power_controller_reconstruction"][
                "deliberately_unimplemented"
            ],
        )

    def test_boolean_userclient_properties_reject_empty_osdata(self):
        userclient = (
            CANDIDATE / "ApplePMUUserClient.cpp"
        ).read_text(encoding="latin-1")

        for key in ("FileServer", "SleepNow"):
            start = userclient.index(f'getObject("{key}")')
            next_property = userclient.find("dict->getObject(", start + 1)
            end = next_property if next_property != -1 else len(userclient)
            branch = userclient[start:end]
            self.assertIn("getLength() < sizeof(UInt8)", branch)
            self.assertIn("return kIOReturnBadArgument;", branch)
            self.assertIn("getBytesNoCopy()", branch)
            self.assertLess(
                branch.index("getLength() < sizeof(UInt8)"),
                branch.index("getBytesNoCopy()"),
            )

    def test_legacy_autowake_autopower_redirects_match_snow_applecuda(self):
        userclient = (
            CANDIDATE / "ApplePMUUserClient.cpp"
        ).read_text(encoding="latin-1")
        cuda_userclient = (
            ROOT / "src/powerpc/AppleCuda-110.0.2/AppleCudaUserClient.cpp"
        ).read_text(encoding="latin-1")

        for key, message in (
            ("AutoWake", "kIOPMUMessageLegacyAutoWake"),
            ("AutoPower", "kIOPMUMessageLegacyAutoPower"),
        ):
            self.assertIn(f'getObject("{key}")', userclient)
            self.assertIn(message, userclient)
            self.assertIn(f'getObject("{key}")', cuda_userclient)
            self.assertIn(message, cuda_userclient)

        self.assertIn('getObject("AutoWakePriv")', userclient)
        self.assertIn('getObject("AutoPowerPriv")', userclient)
        self.assertIn("theInterface->setWakeTime(newTime)", userclient)
        self.assertIn("theInterface->setPowerOnTime(newTime)", userclient)

        for private_key in ("AutoWakePriv", "AutoPowerPriv"):
            start = userclient.index(f'getObject("{private_key}")')
            next_property = userclient.find("dict->getObject(", start + 1)
            end = next_property if next_property != -1 else len(userclient)
            branch = userclient[start:end]
            self.assertIn("data->getLength() == sizeof(UInt32)", branch)
            self.assertIn("return kIOReturnSuccess;", branch)

    def test_wake_on_ring_matches_snow_applecuda_unsupported_contract(self):
        userclient = (
            CANDIDATE / "ApplePMUUserClient.cpp"
        ).read_text(encoding="latin-1")
        cuda_userclient = (
            ROOT / "src/powerpc/AppleCuda-110.0.2/AppleCudaUserClient.cpp"
        ).read_text(encoding="latin-1")

        for source in (userclient, cuda_userclient):
            key = source.index('dict->getObject("WakeOnRing")')
            start = source.rfind("if", 0, key)
            next_property = source.find("dict->getObject(", key + 1)
            end = next_property if next_property != -1 else len(source)
            branch = source[start:end]
            self.assertIn("OSDynamicCast", branch)
            self.assertIn("OSData", branch)
            self.assertIn("kIOReturnUnsupported", branch)

        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        compatibility = manifest["userclient_compatibility"]
        self.assertIn(
            "WakeOnRing OSData compatibility rejection with kIOReturnUnsupported matching Snow AppleCuda",
            compatibility["implemented"],
        )
        self.assertEqual(compatibility["deliberately_unimplemented"], [])
        self.assertIn("no PMU modem-ring hardware protocol is inferred",
                      compatibility["boundary"])

    def test_snow_scheduler_uses_root_domain_relative_seconds(self):
        scheduler = (
            ROOT
            / "src/powerpc/IOKitUser-514.16.50"
            / "pwr_mgt.subproj/IOPMAutoWake.c"
        ).read_text(encoding="latin-1")

        self.assertIn("kIOPMSettingAutoWakeSecondsKey", scheduler)
        self.assertIn("kIOPMSettingAutoPowerSecondsKey", scheduler)
        self.assertIn("IORegistryEntrySetCFProperty", scheduler)
        self.assertIn("diff_secs", scheduler)

    def test_fileserver_uses_powerup_event_read_modify_write(self):
        source = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        misc = (CANDIDATE / "pmumisc.h").read_text(encoding="latin-1")

        self.assertIn("kPMUpowerUpEvents", misc)
        self.assertIn("= 0x8F", misc)
        self.assertIn("kPMUgetPowerUpEvents", source)
        self.assertIn("kPMUsetPowerUpEvents", source)
        self.assertIn("kPMUwakeUpOnACInsert", source)
        self.assertIn('publishFeature("FileServer")', source)
        self.assertIn("gPMRestartPowerLossSymbol", source)
        self.assertIn("gPMAutoWakeSymbol", source)
        self.assertIn("gPMAutoPowerSymbol", source)

    def test_userclient_manifest_preserves_timer_hardware_boundary(self):
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        authority = manifest["apple_snow_userclient_authority"]
        self.assertEqual(
            authority["apple_tag_commit"],
            "9ffadd585758abb84d7b2a2c9d722a991d93d29c",
        )
        self.assertEqual(
            authority["files"]["AppleCudaUserClient.cpp"],
            "e344bd0a1ebac3ffc2309dd542c2dce4aef4ca98",
        )

        compatibility = manifest["userclient_compatibility"]
        self.assertIn(
            "legacy AutoWake message redirect",
            compatibility["implemented"],
        )
        self.assertIn(
            "root-domain AutoWakeSeconds callback",
            compatibility["implemented"],
        )
        self.assertIn(
            "root-domain AutoPowerSeconds callback",
            compatibility["implemented"],
        )
        self.assertIn(
            "private AutoPowerPriv direct PMU startup programming from Snow relative seconds",
            compatibility["implemented"],
        )
        self.assertIn(
            "WakeOnRing OSData compatibility rejection with kIOReturnUnsupported matching Snow AppleCuda",
            compatibility["implemented"],
        )
        self.assertEqual(compatibility["deliberately_unimplemented"], [])

        startup = manifest["scheduled_power_on_reconstruction"]
        self.assertEqual(startup["wire_command"], "kPMUstartupTimer 0x8E")
        self.assertIn("selector 0x00", startup["wire_set"])
        self.assertIn("selector 0x02", startup["wire_disable"])

    def test_manifest_pins_newworld_apple_startup_timer_evidence(self):
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        evidence = manifest["newworld_startup_timer_evidence"]

        rom = evidence["newworld_rom"]
        self.assertEqual(
            rom["commit"],
            "65240a0d607c1904c2d319974e2ef05274c00f6b",
        )
        self.assertEqual(
            rom["tree"],
            "c3566589a6ddac17f2ef36e3c1bbe806eeb1ed60",
        )
        self.assertEqual(
            rom["plugins"]["pmu-99"]["blob"],
            "0456d357fd4330523037237ff4085bb2dec1854b",
        )
        self.assertEqual(
            rom["plugins"]["pmu-2000"]["blob"],
            "2628d463b386908e6748938f1eaf5230c4c2324c",
        )
        self.assertEqual(rom["plugins"]["pmu"]["startup_dispatch"], "absent")

        protocol = evidence["recovered_protocol"]
        self.assertEqual(protocol["command"], "0x8E")
        self.assertIn("selector 0x00", protocol["set"])
        self.assertIn("selector 0x01", protocol["get"])
        self.assertIn("selector 0x02", protocol["disable"])
        self.assertIn("0x80 set", protocol["wake_separation"])

        annotation = evidence["dispatch_annotation"]
        self.assertEqual(
            annotation["commit"],
            "96730fe65d79c631a1aaaa38e5b9d1817d28ad1d",
        )
        self.assertEqual(
            annotation["blob"],
            "3aff5afd3e3856551cd0524c5a2c90211390b603",
        )
        self.assertIn("not wire-protocol authority", annotation["role"])

        older = evidence["older_apple_wake_authority"]
        self.assertEqual(
            older["commit"],
            "9dd3c4bef84df2ea30f5ec2c5e97b043e8267b3f",
        )
        self.assertEqual(
            older["files"][
                "base/SuperMarioProj.1994-02-09/Internal/Asm/PowerPrivEqu.a"
            ],
            "e6045e5fdb2d69b939a5115ba9d5b1f92ff106bf",
        )
        self.assertEqual(
            older["files"][
                "base/SuperMarioProj.1994-02-09/OS/PowerMgr/PowerMgr.a"
            ],
            "22097317c9eaa8df0f8e54d8516221a9de73b0f0",
        )
        self.assertIn("wake-only", older["role"])

    def test_manifest_pins_non_apple_evidence_as_corroboration_only(self):
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        self.assertEqual(
            manifest["later_interface_evidence"]["commit"],
            "1803de6542e90ac878fd99aa808b15449a124fb4",
        )
        self.assertIn(
            "not Snow source authority",
            manifest["later_interface_evidence"]["role"],
        )
        commits = {
            item["repo"]: item["commit"]
            for item in manifest["speed_lifecycle_corroboration"]
        }
        self.assertEqual(
            commits["torvalds/linux"],
            "09a36f3815fa2b8b490d085bd52abe1817fe9b25",
        )
        self.assertEqual(
            commits["2waymirror/freebsd"],
            "29ea1ed6eb4abf9a89c0cff40da649fe4cefb240",
        )


if __name__ == "__main__":
    unittest.main()
