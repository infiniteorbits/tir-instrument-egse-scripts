import pyvisa
import lab.visa.power_supplies.hmp as psu


class PowerSupplyRessource:
    def __init__(self):
        self.power_supply_object = None
        self.power_supply_resource = None

    def get_resource(self, power_supply_access):
        self.rm = pyvisa.ResourceManager()
        self.power_supply_resource = self.rm.open_resource(power_supply_access)
        self.power_supply_object = psu.Hmp2020(self.power_supply_resource)
        return self.power_supply_object
    
    def close_resource(self):
        if self.power_supply_object and self.power_supply_resource:
            try:
                self.power_supply_object.channels[0].enabled = False
                self.power_supply_object.channels[0].power_supply.output_enabled = False
                self.power_supply_resource.close()
            except Exception as e:
                raise RuntimeError(f"Failed to close power supply resource: {e}")
            self.power_supply_resource = None
            self.power_supply_object = None