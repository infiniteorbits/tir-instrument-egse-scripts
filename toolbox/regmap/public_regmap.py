from enum import IntEnum, IntFlag

class classproperty(property):
    def __get__(self, cls, owner):
        return classmethod(self.fget).__get__(None, owner)()

class Range:
    def __init__(self, path, address_width, data_width, start_address=0, end_address=0, offset=0, device_class=None):
        self.path = path
        self.address_width = address_width
        self.data_width = data_width
        self.start_address = start_address
        self.end_address = end_address
        self.size = end_address - start_address + 1
        self.offset = offset
        self.device_class = device_class
        
    def device(self, accessor):
        return self.device_class(accessor)

class Device:
    def __init__(self, accessor):
        self.accessor = accessor
         
    def _read_register(self, register):
        return self.accessor.read(register.index)
         
    def _write_register(self, register, value):
        self.accessor.write(register.index, value)
         
    def _read_feature(self, register, feature):
        return feature.type((self._read_register(register) & feature.mask) >> feature.shift)
         
    def _write_feature(self, register, feature, value):
        v = (self._read_register(register) & ~feature.mask)
        self._write_register(register, v | ((int(value) << feature.shift) & feature.mask))

class Register:
    def __init__(self, device):
        self.device = device

    @property
    def value(self):
        return self.device._read_register(self)
    
    @value.setter
    def value(self, v):
        self.device._write_register(self, v)

class Configuration(Device):
    name = 'configuration'
    path = ['devices', 'configuration']
    register_width = 32
    __slots__ = ()
    
    class ScanDirectionX(IntEnum):
        left_to_right = 1
        right_to_left = 0
        
    class ScanDirectionY(IntEnum):
        down_to_up = 1
        up_to_down = 0
        
    class OutputNumber(IntEnum):
        two = 0
        four = 1
        
    class RunModes(IntEnum):
        free_running = 0
        triggered_free_running = 1
        triggered_one_shot = 2
        
    class SensorEmulatorSelection(IntEnum):
        disabled = 0
        full_scale_30fps = 1
        full_scale_60fps = 2
        
    class VideoAdcTestPattern(IntEnum):
        disabled = 0
        alternating_checkerboard = 1
        one_zero_word_toggle = 2
        
    class TriggerSourceEnum(IntEnum):
        external_cc_line_1 = 0
        external_cc_line_2 = 1
        external_cc_line_3 = 2
        external_cc_line_4 = 3
        telecommand = 4
        
    def __init__(self, accessor):
        super().__init__(accessor)
        self.resolution_x = self.ResolutionX(self)
        self.resolution_y = self.ResolutionY(self)
        self.start_pos_x = self.StartPosX(self)
        self.start_pos_y = self.StartPosY(self)
        self.scanning_direction = self.ScanningDirection(self)
        self.analog_output_number = self.AnalogOutputNumber(self)
        self.integration_time = self.IntegrationTime(self)
        self.interline_time = self.InterlineTime(self)
        self.interframe_time = self.InterframeTime(self)
        self.integration_capacitance = self.IntegrationCapacitance(self)
        self.dacgsk_overwrite = self.DacgskOverwrite(self)
        self.run_mode = self.RunMode(self)
        self.anc_enable = self.AncEnable(self)
        self.trigger_parameters = self.TriggerParameters(self)
        self.misc_parameters = self.MiscParameters(self)
        self.keep_alive_timeout = self.KeepAliveTimeout(self)
        self.sensor_emulator = self.SensorEmulator(self)
        self.video_adc_test_pattern_selection = self.VideoAdcTestPatternSelection(self)
        
    class ResolutionX(Register):
        index = 0
        shadowed = False
        __slots__ = ()
        
        class ResolutionX:
            access = 'rw'
            shift = 0
            width = 11
            mask = 0x7FF
            reset_value = 1280
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def resolution_x(self):
            return self.device._read_feature(self, self.ResolutionX)
            
        @resolution_x.setter
        def resolution_x(self, value):
            self.device._write_feature(self, self.ResolutionX, value)
            
        
    class ResolutionY(Register):
        index = 1
        shadowed = False
        __slots__ = ()
        
        class ResolutionY:
            access = 'rw'
            shift = 0
            width = 11
            mask = 0x7FF
            reset_value = 1024
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def resolution_y(self):
            return self.device._read_feature(self, self.ResolutionY)
            
        @resolution_y.setter
        def resolution_y(self, value):
            self.device._write_feature(self, self.ResolutionY, value)
            
        
    class StartPosX(Register):
        index = 2
        shadowed = False
        __slots__ = ()
        
        class StartPosX:
            access = 'rw'
            shift = 0
            width = 11
            mask = 0x7FF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def start_pos_x(self):
            return self.device._read_feature(self, self.StartPosX)
            
        @start_pos_x.setter
        def start_pos_x(self, value):
            self.device._write_feature(self, self.StartPosX, value)
            
        
    class StartPosY(Register):
        index = 3
        shadowed = False
        __slots__ = ()
        
        class StartPosY:
            access = 'rw'
            shift = 0
            width = 11
            mask = 0x7FF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def start_pos_y(self):
            return self.device._read_feature(self, self.StartPosY)
            
        @start_pos_y.setter
        def start_pos_y(self, value):
            self.device._write_feature(self, self.StartPosY, value)
            
        
    class ScanningDirection(Register):
        index = 4
        shadowed = False
        __slots__ = ()
        
        class ScanningDirectionX:
            access = 'rw'
            shift = 0
            width = 1
            mask = 0x1
            reset_value = 1
            
            @classproperty
            def type(cls):
                return Configuration.ScanDirectionX
                
            
        @property
        def scanning_direction_x(self):
            return self.device._read_feature(self, self.ScanningDirectionX)
            
        @scanning_direction_x.setter
        def scanning_direction_x(self, value):
            self.device._write_feature(self, self.ScanningDirectionX, value)
            
        class ScanningDirectionY:
            access = 'rw'
            shift = 1
            width = 1
            mask = 0x2
            reset_value = 1
            
            @classproperty
            def type(cls):
                return Configuration.ScanDirectionY
                
            
        @property
        def scanning_direction_y(self):
            return self.device._read_feature(self, self.ScanningDirectionY)
            
        @scanning_direction_y.setter
        def scanning_direction_y(self, value):
            self.device._write_feature(self, self.ScanningDirectionY, value)
            
        
    class AnalogOutputNumber(Register):
        index = 8
        shadowed = False
        __slots__ = ()
        
        class AnalogOutputNumber:
            access = 'rw'
            shift = 0
            width = 1
            mask = 0x1
            reset_value = 0
            
            @classproperty
            def type(cls):
                return Configuration.OutputNumber
                
            
        @property
        def analog_output_number(self):
            return self.device._read_feature(self, self.AnalogOutputNumber)
            
        @analog_output_number.setter
        def analog_output_number(self, value):
            self.device._write_feature(self, self.AnalogOutputNumber, value)
            
        
    class IntegrationTime(Register):
        index = 9
        shadowed = False
        __slots__ = ()
        
        class IntegrationTime:
            access = 'rw'
            shift = 0
            width = 14
            mask = 0x3FFF
            reset_value = 1260
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def integration_time(self):
            return self.device._read_feature(self, self.IntegrationTime)
            
        @integration_time.setter
        def integration_time(self, value):
            self.device._write_feature(self, self.IntegrationTime, value)
            
        
    class InterlineTime(Register):
        index = 10
        shadowed = False
        __slots__ = ()
        
        class InterlineTime:
            access = 'rw'
            shift = 0
            width = 9
            mask = 0x1FF
            reset_value = 71
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def interline_time(self):
            return self.device._read_feature(self, self.InterlineTime)
            
        @interline_time.setter
        def interline_time(self, value):
            self.device._write_feature(self, self.InterlineTime, value)
            
        
    class InterframeTime(Register):
        index = 11
        shadowed = False
        __slots__ = ()
        
        class InterframeTime:
            access = 'rw'
            shift = 0
            width = 8
            mask = 0xFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def interframe_time(self):
            return self.device._read_feature(self, self.InterframeTime)
            
        @interframe_time.setter
        def interframe_time(self, value):
            self.device._write_feature(self, self.InterframeTime, value)
            
        
    class IntegrationCapacitance(Register):
        index = 12
        shadowed = False
        __slots__ = ()
        
        class Gain:
            access = 'rw'
            shift = 0
            width = 3
            mask = 0x7
            reset_value = 6
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def gain(self):
            return self.device._read_feature(self, self.Gain)
            
        @gain.setter
        def gain(self, value):
            self.device._write_feature(self, self.Gain, value)
            
        
    class DacgskOverwrite(Register):
        index = 13
        shadowed = False
        __slots__ = ()
        
        class OverwriteEnable:
            access = 'rw'
            shift = 15
            width = 1
            mask = 0x8000
            reset_value = 0
            
            @classproperty
            def type(cls):
                return bool
                
            
        @property
        def overwrite_enable(self):
            return self.device._read_feature(self, self.OverwriteEnable)
            
        @overwrite_enable.setter
        def overwrite_enable(self, value):
            self.device._write_feature(self, self.OverwriteEnable, value)
            
        class Reserved:
            access = 'rw'
            shift = 10
            width = 5
            mask = 0x7C00
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def reserved(self):
            return self.device._read_feature(self, self.Reserved)
            
        @reserved.setter
        def reserved(self, value):
            self.device._write_feature(self, self.Reserved, value)
            
        class Dacgsk:
            access = 'rw'
            shift = 0
            width = 10
            mask = 0x3FF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def dacgsk(self):
            return self.device._read_feature(self, self.Dacgsk)
            
        @dacgsk.setter
        def dacgsk(self, value):
            self.device._write_feature(self, self.Dacgsk, value)
            
        
    class RunMode(Register):
        index = 16
        shadowed = False
        __slots__ = ()
        
        class TriggerMode:
            access = 'rw'
            shift = 0
            width = 2
            mask = 0x3
            reset_value = 0
            
            @classproperty
            def type(cls):
                return Configuration.RunModes
                
            
        @property
        def trigger_mode(self):
            return self.device._read_feature(self, self.TriggerMode)
            
        @trigger_mode.setter
        def trigger_mode(self, value):
            self.device._write_feature(self, self.TriggerMode, value)
            
        
    class AncEnable(Register):
        index = 17
        shadowed = False
        __slots__ = ()
        
        class AncEnable:
            access = 'rw'
            shift = 0
            width = 1
            mask = 0x1
            reset_value = 0
            
            @classproperty
            def type(cls):
                return bool
                
            
        @property
        def anc_enable(self):
            return self.device._read_feature(self, self.AncEnable)
            
        @anc_enable.setter
        def anc_enable(self, value):
            self.device._write_feature(self, self.AncEnable, value)
            
        
    class TriggerParameters(Register):
        index = 18
        shadowed = False
        __slots__ = ()
        
        class Reserved:
            access = 'rw'
            shift = 3
            width = 29
            mask = 0xFFFFFFF8
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def reserved(self):
            return self.device._read_feature(self, self.Reserved)
            
        @reserved.setter
        def reserved(self, value):
            self.device._write_feature(self, self.Reserved, value)
            
        class TriggerSource:
            access = 'rw'
            shift = 0
            width = 3
            mask = 0x7
            reset_value = 0
            
            @classproperty
            def type(cls):
                return Configuration.TriggerSourceEnum
                
            
        @property
        def trigger_source(self):
            return self.device._read_feature(self, self.TriggerSource)
            
        @trigger_source.setter
        def trigger_source(self, value):
            self.device._write_feature(self, self.TriggerSource, value)
            
        
    class MiscParameters(Register):
        index = 19
        shadowed = False
        __slots__ = ()
        
        class Reserved:
            access = 'rw'
            shift = 2
            width = 30
            mask = 0xFFFFFFFC
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def reserved(self):
            return self.device._read_feature(self, self.Reserved)
            
        @reserved.setter
        def reserved(self, value):
            self.device._write_feature(self, self.Reserved, value)
            
        class OvertemperatureShutdownEnable:
            access = 'rw'
            shift = 1
            width = 1
            mask = 0x2
            reset_value = 0
            
            @classproperty
            def type(cls):
                return bool
                
            
        @property
        def overtemperature_shutdown_enable(self):
            return self.device._read_feature(self, self.OvertemperatureShutdownEnable)
            
        @overtemperature_shutdown_enable.setter
        def overtemperature_shutdown_enable(self, value):
            self.device._write_feature(self, self.OvertemperatureShutdownEnable, value)
            
        class OvervoltageShutdownEnable:
            access = 'rw'
            shift = 0
            width = 1
            mask = 0x1
            reset_value = 0
            
            @classproperty
            def type(cls):
                return bool
                
            
        @property
        def overvoltage_shutdown_enable(self):
            return self.device._read_feature(self, self.OvervoltageShutdownEnable)
            
        @overvoltage_shutdown_enable.setter
        def overvoltage_shutdown_enable(self, value):
            self.device._write_feature(self, self.OvervoltageShutdownEnable, value)
            
        
    class KeepAliveTimeout(Register):
        index = 20
        shadowed = False
        __slots__ = ()
        
        class KeepAliveTimeout:
            access = 'rw'
            shift = 0
            width = 32
            mask = 0xFFFFFFFF
            reset_value = 10000
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def keep_alive_timeout(self):
            return self.device._read_feature(self, self.KeepAliveTimeout)
            
        @keep_alive_timeout.setter
        def keep_alive_timeout(self, value):
            self.device._write_feature(self, self.KeepAliveTimeout, value)
            
        
    class SensorEmulator(Register):
        index = 24
        shadowed = False
        __slots__ = ()
        
        class EmulatorSelection:
            access = 'rw'
            shift = 0
            width = 2
            mask = 0x3
            reset_value = 0
            
            @classproperty
            def type(cls):
                return Configuration.SensorEmulatorSelection
                
            
        @property
        def emulator_selection(self):
            return self.device._read_feature(self, self.EmulatorSelection)
            
        @emulator_selection.setter
        def emulator_selection(self, value):
            self.device._write_feature(self, self.EmulatorSelection, value)
            
        
    class VideoAdcTestPatternSelection(Register):
        index = 25
        shadowed = False
        __slots__ = ()
        
        class PatternSelection:
            access = 'rw'
            shift = 0
            width = 4
            mask = 0xF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return Configuration.VideoAdcTestPattern
                
            
        @property
        def pattern_selection(self):
            return self.device._read_feature(self, self.PatternSelection)
            
        @pattern_selection.setter
        def pattern_selection(self, value):
            self.device._write_feature(self, self.PatternSelection, value)
            
        
    
class Status(Device):
    name = 'status'
    path = ['devices', 'status']
    register_width = 32
    __slots__ = ()
    
    def __init__(self, accessor):
        super().__init__(accessor)
        self.serial_number = self.SerialNumber(self)
        self.sw_version = self.SwVersion(self)
        self.fpga_version = self.FpgaVersion(self)
        self.sensor_temperature = self.SensorTemperature(self)
        self.fpga_die_temperature = self.FpgaDieTemperature(self)
        self.fpga_vcc = self.FpgaVcc(self)
        self.fpga_vccio0 = self.FpgaVccio0(self)
        self.fpga_vccio1 = self.FpgaVccio1(self)
        self.fpga_vccio4 = self.FpgaVccio4(self)
        self.fpga_vccaux = self.FpgaVccaux(self)
        self.fpga_vm_5v = self.FpgaVm5v(self)
        self.fpga_vm_3v75 = self.FpgaVm3v75(self)
        self.fpga_vm_vsk = self.FpgaVmVsk(self)
        self.fpga_vm_2v75 = self.FpgaVm2v75(self)
        self.ovr_state = self.OvrState(self)
        self.accurate_sensor_temperature = self.AccurateSensorTemperature(self)
        self.sensor_dacgsk = self.SensorDacgsk(self)
        
    class SerialNumber(Register):
        index = 0
        shadowed = False
        __slots__ = ()
        
        class SerialNumber:
            access = 'r'
            shift = 0
            width = 32
            mask = 0xFFFFFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def serial_number(self):
            return self.device._read_feature(self, self.SerialNumber)
            
        @serial_number.setter
        def serial_number(self, value):
            self.device._write_feature(self, self.SerialNumber, value)
            
        
    class SwVersion(Register):
        index = 1
        shadowed = False
        __slots__ = ()
        
        class VersionMajor:
            access = 'r'
            shift = 24
            width = 8
            mask = 0xFF000000
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def version_major(self):
            return self.device._read_feature(self, self.VersionMajor)
            
        @version_major.setter
        def version_major(self, value):
            self.device._write_feature(self, self.VersionMajor, value)
            
        class VersionMinor:
            access = 'r'
            shift = 16
            width = 8
            mask = 0xFF0000
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def version_minor(self):
            return self.device._read_feature(self, self.VersionMinor)
            
        @version_minor.setter
        def version_minor(self, value):
            self.device._write_feature(self, self.VersionMinor, value)
            
        class VersionBuild:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def version_build(self):
            return self.device._read_feature(self, self.VersionBuild)
            
        @version_build.setter
        def version_build(self, value):
            self.device._write_feature(self, self.VersionBuild, value)
            
        
    class FpgaVersion(Register):
        index = 2
        shadowed = False
        __slots__ = ()
        
        class FpgaVersion:
            access = 'r'
            shift = 0
            width = 32
            mask = 0xFFFFFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def fpga_version(self):
            return self.device._read_feature(self, self.FpgaVersion)
            
        @fpga_version.setter
        def fpga_version(self, value):
            self.device._write_feature(self, self.FpgaVersion, value)
            
        
    class SensorTemperature(Register):
        index = 3
        shadowed = False
        __slots__ = ()
        
        class Tsensor:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tsensor(self):
            return self.device._read_feature(self, self.Tsensor)
            
        @tsensor.setter
        def tsensor(self, value):
            self.device._write_feature(self, self.Tsensor, value)
            
        
    class FpgaDieTemperature(Register):
        index = 4
        shadowed = False
        __slots__ = ()
        
        class Tfpga:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tfpga(self):
            return self.device._read_feature(self, self.Tfpga)
            
        @tfpga.setter
        def tfpga(self, value):
            self.device._write_feature(self, self.Tfpga, value)
            
        
    class FpgaVcc(Register):
        index = 5
        shadowed = False
        __slots__ = ()
        
        class Vcc:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vcc(self):
            return self.device._read_feature(self, self.Vcc)
            
        @vcc.setter
        def vcc(self, value):
            self.device._write_feature(self, self.Vcc, value)
            
        
    class FpgaVccio0(Register):
        index = 6
        shadowed = False
        __slots__ = ()
        
        class Vccio0:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vccio0(self):
            return self.device._read_feature(self, self.Vccio0)
            
        @vccio0.setter
        def vccio0(self, value):
            self.device._write_feature(self, self.Vccio0, value)
            
        
    class FpgaVccio1(Register):
        index = 7
        shadowed = False
        __slots__ = ()
        
        class Vccio1:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vccio1(self):
            return self.device._read_feature(self, self.Vccio1)
            
        @vccio1.setter
        def vccio1(self, value):
            self.device._write_feature(self, self.Vccio1, value)
            
        
    class FpgaVccio4(Register):
        index = 8
        shadowed = False
        __slots__ = ()
        
        class Vccio4:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vccio4(self):
            return self.device._read_feature(self, self.Vccio4)
            
        @vccio4.setter
        def vccio4(self, value):
            self.device._write_feature(self, self.Vccio4, value)
            
        
    class FpgaVccaux(Register):
        index = 9
        shadowed = False
        __slots__ = ()
        
        class Vccaux:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vccaux(self):
            return self.device._read_feature(self, self.Vccaux)
            
        @vccaux.setter
        def vccaux(self, value):
            self.device._write_feature(self, self.Vccaux, value)
            
        
    class FpgaVm5v(Register):
        index = 10
        shadowed = False
        __slots__ = ()
        
        class Vcc5v:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vcc_5v(self):
            return self.device._read_feature(self, self.Vcc5v)
            
        @vcc_5v.setter
        def vcc_5v(self, value):
            self.device._write_feature(self, self.Vcc5v, value)
            
        
    class FpgaVm3v75(Register):
        index = 11
        shadowed = False
        __slots__ = ()
        
        class Vcc3v75:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vcc_3v75(self):
            return self.device._read_feature(self, self.Vcc3v75)
            
        @vcc_3v75.setter
        def vcc_3v75(self, value):
            self.device._write_feature(self, self.Vcc3v75, value)
            
        
    class FpgaVmVsk(Register):
        index = 12
        shadowed = False
        __slots__ = ()
        
        class VccVsk:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vcc_vsk(self):
            return self.device._read_feature(self, self.VccVsk)
            
        @vcc_vsk.setter
        def vcc_vsk(self, value):
            self.device._write_feature(self, self.VccVsk, value)
            
        
    class FpgaVm2v75(Register):
        index = 13
        shadowed = False
        __slots__ = ()
        
        class Vcc2v75:
            access = 'r'
            shift = 0
            width = 12
            mask = 0xFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def vcc_2v75(self):
            return self.device._read_feature(self, self.Vcc2v75)
            
        @vcc_2v75.setter
        def vcc_2v75(self, value):
            self.device._write_feature(self, self.Vcc2v75, value)
            
        
    class OvrState(Register):
        index = 14
        shadowed = False
        __slots__ = ()
        
        class Reserved:
            access = 'r'
            shift = 11
            width = 21
            mask = 0xFFFFF800
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def reserved(self):
            return self.device._read_feature(self, self.Reserved)
            
        @reserved.setter
        def reserved(self, value):
            self.device._write_feature(self, self.Reserved, value)
            
        class DetectionState:
            access = 'r'
            shift = 0
            width = 11
            mask = 0x7FF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def detection_state(self):
            return self.device._read_feature(self, self.DetectionState)
            
        @detection_state.setter
        def detection_state(self, value):
            self.device._write_feature(self, self.DetectionState, value)
            
        
    class AccurateSensorTemperature(Register):
        index = 15
        shadowed = False
        __slots__ = ()
        
        class Tsensor:
            access = 'r'
            shift = 0
            width = 14
            mask = 0x3FFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tsensor(self):
            return self.device._read_feature(self, self.Tsensor)
            
        @tsensor.setter
        def tsensor(self, value):
            self.device._write_feature(self, self.Tsensor, value)
            
        
    class SensorDacgsk(Register):
        index = 16
        shadowed = False
        __slots__ = ()
        
        class Reserved:
            access = 'r'
            shift = 10
            width = 6
            mask = 0xFC00
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def reserved(self):
            return self.device._read_feature(self, self.Reserved)
            
        @reserved.setter
        def reserved(self, value):
            self.device._write_feature(self, self.Reserved, value)
            
        class Dacgsk:
            access = 'r'
            shift = 0
            width = 10
            mask = 0x3FF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def dacgsk(self):
            return self.device._read_feature(self, self.Dacgsk)
            
        @dacgsk.setter
        def dacgsk(self, value):
            self.device._write_feature(self, self.Dacgsk, value)
            
        
    
class Statistics(Device):
    name = 'statistics'
    path = ['devices', 'statistics']
    register_width = 32
    __slots__ = ()
    
    def __init__(self, accessor):
        super().__init__(accessor)
        self.tmtc_stats_tc_received_from_pf_count = self.TmtcStatsTcReceivedFromPfCount(self)
        self.tmtc_stats_tm_sent_to_pf_count = self.TmtcStatsTmSentToPfCount(self)
        self.tmtc_stats_invalid_address_count = self.TmtcStatsInvalidAddressCount(self)
        self.tmtc_stats_invalid_mode_count = self.TmtcStatsInvalidModeCount(self)
        self.tmtc_stats_unimplemented_count = self.TmtcStatsUnimplementedCount(self)
        self.pf_framer_overflow_count = self.PfFramerOverflowCount(self)
        self.pf_framer_flush_count = self.PfFramerFlushCount(self)
        self.pf_framer_wrong_header_checksum_count = self.PfFramerWrongHeaderChecksumCount(self)
        self.pf_framer_wrong_data_checksum_count = self.PfFramerWrongDataChecksumCount(self)
        
    class TmtcStatsTcReceivedFromPfCount(Register):
        index = 0
        shadowed = False
        __slots__ = ()
        
        class TmtcStatsTcReceivedFromPfCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tmtc_stats_tc_received_from_pf_count(self):
            return self.device._read_feature(self, self.TmtcStatsTcReceivedFromPfCount)
            
        @tmtc_stats_tc_received_from_pf_count.setter
        def tmtc_stats_tc_received_from_pf_count(self, value):
            self.device._write_feature(self, self.TmtcStatsTcReceivedFromPfCount, value)
            
        
    class TmtcStatsTmSentToPfCount(Register):
        index = 1
        shadowed = False
        __slots__ = ()
        
        class TmtcStatsTmSentToPfCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tmtc_stats_tm_sent_to_pf_count(self):
            return self.device._read_feature(self, self.TmtcStatsTmSentToPfCount)
            
        @tmtc_stats_tm_sent_to_pf_count.setter
        def tmtc_stats_tm_sent_to_pf_count(self, value):
            self.device._write_feature(self, self.TmtcStatsTmSentToPfCount, value)
            
        
    class TmtcStatsInvalidAddressCount(Register):
        index = 2
        shadowed = False
        __slots__ = ()
        
        class TmtcStatsInvalidAddressCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tmtc_stats_invalid_address_count(self):
            return self.device._read_feature(self, self.TmtcStatsInvalidAddressCount)
            
        @tmtc_stats_invalid_address_count.setter
        def tmtc_stats_invalid_address_count(self, value):
            self.device._write_feature(self, self.TmtcStatsInvalidAddressCount, value)
            
        
    class TmtcStatsInvalidModeCount(Register):
        index = 3
        shadowed = False
        __slots__ = ()
        
        class TmtcStatsInvalidModeCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tmtc_stats_invalid_mode_count(self):
            return self.device._read_feature(self, self.TmtcStatsInvalidModeCount)
            
        @tmtc_stats_invalid_mode_count.setter
        def tmtc_stats_invalid_mode_count(self, value):
            self.device._write_feature(self, self.TmtcStatsInvalidModeCount, value)
            
        
    class TmtcStatsUnimplementedCount(Register):
        index = 4
        shadowed = False
        __slots__ = ()
        
        class TmtcStatsUnimplementedCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def tmtc_stats_unimplemented_count(self):
            return self.device._read_feature(self, self.TmtcStatsUnimplementedCount)
            
        @tmtc_stats_unimplemented_count.setter
        def tmtc_stats_unimplemented_count(self, value):
            self.device._write_feature(self, self.TmtcStatsUnimplementedCount, value)
            
        
    class PfFramerOverflowCount(Register):
        index = 5
        shadowed = False
        __slots__ = ()
        
        class PfFramerOverflowCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def pf_framer_overflow_count(self):
            return self.device._read_feature(self, self.PfFramerOverflowCount)
            
        @pf_framer_overflow_count.setter
        def pf_framer_overflow_count(self, value):
            self.device._write_feature(self, self.PfFramerOverflowCount, value)
            
        
    class PfFramerFlushCount(Register):
        index = 6
        shadowed = False
        __slots__ = ()
        
        class PfFramerFlushCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def pf_framer_flush_count(self):
            return self.device._read_feature(self, self.PfFramerFlushCount)
            
        @pf_framer_flush_count.setter
        def pf_framer_flush_count(self, value):
            self.device._write_feature(self, self.PfFramerFlushCount, value)
            
        
    class PfFramerWrongHeaderChecksumCount(Register):
        index = 7
        shadowed = False
        __slots__ = ()
        
        class PfFramerWrongHeaderChecksumCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def pf_framer_wrong_header_checksum_count(self):
            return self.device._read_feature(self, self.PfFramerWrongHeaderChecksumCount)
            
        @pf_framer_wrong_header_checksum_count.setter
        def pf_framer_wrong_header_checksum_count(self, value):
            self.device._write_feature(self, self.PfFramerWrongHeaderChecksumCount, value)
            
        
    class PfFramerWrongDataChecksumCount(Register):
        index = 8
        shadowed = False
        __slots__ = ()
        
        class PfFramerWrongDataChecksumCount:
            access = 'r'
            shift = 0
            width = 16
            mask = 0xFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def pf_framer_wrong_data_checksum_count(self):
            return self.device._read_feature(self, self.PfFramerWrongDataChecksumCount)
            
        @pf_framer_wrong_data_checksum_count.setter
        def pf_framer_wrong_data_checksum_count(self, value):
            self.device._write_feature(self, self.PfFramerWrongDataChecksumCount, value)
            
        
    
class ScratchPad(Device):
    name = 'scratch_pad'
    path = ['devices', 'scratch_pad']
    register_width = 32
    __slots__ = ()
    
    def __init__(self, accessor):
        super().__init__(accessor)
        self.pad0 = self.Pad0(self)
        self.pad1 = self.Pad1(self)
        
    class Pad0(Register):
        index = 0
        shadowed = False
        __slots__ = ()
        
        class Pad0:
            access = 'rw'
            shift = 0
            width = 32
            mask = 0xFFFFFFFF
            reset_value = 0
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def pad0(self):
            return self.device._read_feature(self, self.Pad0)
            
        @pad0.setter
        def pad0(self, value):
            self.device._write_feature(self, self.Pad0, value)
            
        
    class Pad1(Register):
        index = 1
        shadowed = False
        __slots__ = ()
        
        class Pad1:
            access = 'rw'
            shift = 0
            width = 32
            mask = 0xFFFFFFFF
            reset_value = 4294967295
            
            @classproperty
            def type(cls):
                return int
                
            
        @property
        def pad1(self):
            return self.device._read_feature(self, self.Pad1)
            
        @pad1.setter
        def pad1(self, value):
            self.device._write_feature(self, self.Pad1, value)
            
        
    
camera = Range(
    path=['address_spaces', 'camera'],
    address_width=32,
    data_width=32,
    )
camera.configuration = Range(
    path=['address_spaces', 'camera', 'configuration'],
    address_width=32,
    data_width=32,
    start_address=0x0,
    end_address=0x100,
    offset=0x0,
    device_class=Configuration,
    )
camera.status = Range(
    path=['address_spaces', 'camera', 'status'],
    address_width=32,
    data_width=32,
    start_address=0x100,
    end_address=0x200,
    offset=0x100,
    device_class=Status,
    )
camera.statistics = Range(
    path=['address_spaces', 'camera', 'statistics'],
    address_width=32,
    data_width=32,
    start_address=0x200,
    end_address=0x300,
    offset=0x200,
    device_class=Statistics,
    )
camera.scratch_pad = Range(
    path=['address_spaces', 'camera', 'scratch_pad'],
    address_width=32,
    data_width=32,
    start_address=0x7F8,
    end_address=0x800,
    offset=0x7F8,
    device_class=ScratchPad,
    )
