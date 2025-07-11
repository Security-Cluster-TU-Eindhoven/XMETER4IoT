from ..Measurement import Measurement

class PowerTopMeasurement(Measurement):
    def __init__(self, config, device):
        super.__init__(config, device)
        
    def prepare(self, device):
        pass
    
    def during_run(self, device):
        pass
    
    def after_run(self, device):
        pass
    
    def get_measurement(self, device):
        pass

    # def startMeasurement(self, device):
    #     """ TODO: Figure out what part of this code is actual powertop, and what is running the experiment. """

    #     # Run powertop and save results directly to a CSV file
    #     niceness = self.config.get("misc", {}).get("niceness", -20)
    #     return f"cd {self.executable_path} && {self.run_command} & nice -n {niceness} sudo powertop --csv={self.log_path} -t 10"

    # def retrieveMeasurement(self):
    #     # Return the path to the CSV file
    #     return self.log_path
