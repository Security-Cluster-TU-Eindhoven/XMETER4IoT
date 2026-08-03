from ...measurement import Measurement
from ...input.input_function import InputFunction
from ...experiment_modifier import ExperimentModifier
from ...decorators import register_measurement, register_experiment_modifier
from random import choice, randint, getrandbits
from pathlib import Path

class GeneratePolicies(InputFunction):

    attributes = range(1, 5)
    values = [range((x - 1) * 10 + 1, x * 10 + 1) for x in attributes]
    conditions = range(1, 5)
    decisions = range(0, 2)

    number_of_targets = 0
    number_of_operations = 0
    operators = ['smax', 'smin', 'wmax', 'wmin', 'po', 'do', 'fa', 'wea', 'not']
    def __init__(self, input_path):
        super().__init__(input_path)


    def generate_leaf(self):
        nonce_leaf = self.generate_nonce()
        value = choice(self.decisions)
        value_xored = value^nonce_leaf
        return "[%d]" % value ,"[%d]" % value_xored, "[%d]" % nonce_leaf 

    def generate_policy(self):
        global number_of_targets
        if number_of_targets > 0:
            rand = randint(0, 3)
            if rand == 0:
                operator = self.generate_operator()
                return operator[0], operator[1], operator[2]
            else:
                target = self.generate_target()
                return target[0], target[1], target[2]
        else:
            rand = randint(0, 2)
            if rand == 0:
                leaf = self.generate_leaf()
                return 'not((' + leaf[0] + '))', 'not((' + leaf[1] + '))', 'not((' + leaf[2] + '))'
            elif rand == 1:
                leaf = self.generate_leaf()
                return 'wea((' + leaf[0] + '))', 'wea((' + leaf[1] + '))', 'wea((' + leaf[2] + '))'
            else:
                leaf = self.generate_leaf()
                return leaf[0], leaf[1], leaf[2]

    def generate_operator(self):
        operator = choice(self.operators)
        if operator == 'not':
            subtree = self.generate_policy()
            return 'not((%s))' % subtree[0], 'not((%s))' % subtree[1], 'not((%s))' % subtree[2]
        elif operator == 'wea':
            subtree = self.generate_policy()
            return 'wea((%s))' % subtree[0], 'wea((%s))' % subtree[1], 'wea((%s))' % subtree[2]
        else:
            rand = randint(0, 1)
            subtree1 = self.generate_policy()
            subtree2 = self.generate_policy()
            if rand == 0:
                return '%s((%s), (%s))' % (operator, subtree1[0], subtree2[0]), '%s((%s), (%s))' % (operator, subtree1[1], subtree2[1]), '%s((%s), (%s))' % (operator, subtree1[2], subtree2[2])
            else:
                return '%s((%s), (%s))' % (operator, subtree2[0], subtree1[0]), '%s((%s), (%s))' % (operator, subtree2[1], subtree1[1]), '%s((%s), (%s))' % (operator, subtree2[2], subtree1[2])

    def generate_target(self):
        global number_of_targets
        attr = choice(self.attributes)
        val = choice(self.values[attr - 1])
        cond = choice(self.conditions)
        number_of_targets -= 1
        subtree = self.generate_operator()
        nonce_attr = self.generate_nonce()
        nonce_val = self.generate_nonce()
        nonce_cond = self.generate_nonce()

        #print("what is going on %d" % len(bin(nonce_attr)))

        attr_xored = attr^nonce_attr
        val_xored = val^nonce_val
        cond_xored = cond^nonce_cond

    #generate_target_XORed(attr, val, cond, subtree)

        return "T(%d, %d, %d, (%s))" % (attr, val, cond, subtree[0]), "T(%d, %d, %d, (%s))" % (attr_xored, val_xored, cond_xored, subtree[1]),  "T(%d, %d, %d, (%s))" % (nonce_attr, nonce_val, nonce_cond, subtree[2])

    def generate_target_XORed(self, attr, val, cond, subtree):
        self.generate_target_Nonce(nonce_attr,nonce_val,nonce_cond,subtree)
        return "T(%d, %d, %d, (%s))" % (attr_xored, val_xored, cond_xored, subtree)

    def generate_target_Nonce(self, attr, val, cond, subtree):
        return "T(%d, %d, %d, (%s))" % (attr, val, cond, subtree)

    def generate_query(self, query_length):
        query = ""
        for x in range(0, query_length):
            attr = choice(self.attributes)
            val = choice(self.values[attr - 1])
            query += "{%s, %s}, " % (attr, val)
        return query[:-2]

    def generate_dummy_target():
        decisions = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        decision = choice(decisions)
        return 'D(%d, %d, %d)' % (decision[0], decision[1], decision[2])

    def generate_nonce(self):
        nonce = getrandbits(30)
        #nonce = numpy.random.randint(2**32,10**6,dtype='uint32')
    
        return nonce

    def generate_shares(self, original_policy_path, share0_policy_path, share1_policy_path):
        with open(original_policy_path, "r") as infile:
            for line in infile:
                print(line.split("===")[0])
                print(line.split("===")[1])
                print(line.split("===")[2])
                policy = line.split("===")[2]
                policy_share_a = str()
                policy_share_b = str()

                i = 0
                two = False
            
                while i < len(policy):
                #print (policy[i])
                    value = 0
                    if policy[i].isdigit():
                        if policy[i+1].isdigit():
                            value = int(policy[i]+policy[i+1])
                            print("double %d" % value)
                            two = True
                        else:
                            value = int(policy[i])
                            print("single %d" % value)
                    
                    
                        nonce = generate_nonce()
                        print(nonce)
                        value_xored = value^nonce
                        print(value_xored)
                        if two:
                            policy_share_a += str(value_xored)
                            policy_share_b += str(nonce)
                            i+=1
                            two = False
                        else:
                            policy_share_a += str(value_xored)
                            policy_share_b += str(nonce)
                        #i += 1
                    else:
                        policy_share_a +=policy[i]
                        policy_share_b +=policy[i]
                    i += 1

                print(line.split("===")[0]+"==="+line.split("===")[1]+"==="+policy)
                print(line.split("===")[0]+"==="+line.split("===")[1]+"==="+policy_share_a)
                print(line.split("===")[0]+"==="+line.split("===")[1]+"==="+policy_share_b)
                f = open(share0_policy_path, "a")
                f.write(line.split("===")[0]+"==="+line.split("===")[1]+"==="+policy_share_a)
                f.close()
                f = open(share1_policy_path, "a")
                f.write(line.split("===")[0]+"==="+line.split("===")[1]+"==="+policy_share_b)
                f.close()


    
    def generate_experiment(self, repetitions, max_targets, query_length, original_policy_path, share0_policy_path, share1_policy_path):
        global number_of_targets
    #for t in range(1, max_targets + 1):
        for x in range(1, repetitions + 1):
            t = max_targets
            number_of_targets = max_targets            
            policy = self.generate_policy()
            query = self.generate_query(query_length)
            f = open(original_policy_path, "a")
            f.write("[%d, x, 10, %d]===[%s]===[%s]\n" % (t, x, query, policy[0]))
            f.close()
            f = open(share0_policy_path, "a")
            f.write("[%d, x, 10, %d]===[%s]===[%s]\n" % (t, x, query, policy[1]))
            f.close()
            f = open(share1_policy_path, "a")
            f.write("[%d, x, 10, %d]===[%s]===[%s]\n" % (t, x, query, policy[2]))
            f.close()
            print("[%d, x, 10, %d]===[%s]===[%s]" % (t, x, query, policy[0]))
            print("[%d, x, 10, %d]===[%s]===[%s]" % (t, x, query, policy[1]))
            print("[%d, x, 10, %d]===[%s]===[%s]" % (t, x, query, policy[2]))




@register_experiment_modifier("DAAS.generate_policies")
class PolicyModifier(ExperimentModifier):
    """
    Synchronizes the server address input across all client devices.
    Takes the server's connection host and adds it as an input to all clients.
    """
    
    def __init__(self):
        """
        Initialize the modifier.
        Override if you need configuration.
        """
        super().__init__()
    
    def modify(self, experiment, test_suite_name):
        """
        Modify the experiment by synchronizing server addresses.
        
        :param experiment: The complete experiment dictionary
        :param test_suite_name: The name of the test suite (optional, not used in this modifier)
        :return: Modified experiment dictionary
        """
        # Find the server device (device_id = 1 in this example)
        # defene basedir somehow
        server_device = None
        for device in experiment["devices"]:
            if device["device_id"] == 1:
                server_device = device
                break
        if server_device is None:
            return experiment  # No server found, return unchanged

        base_dir = None
        repetitions = None
        max_targets = None
        query_len = None
        #Get all the parameters from the parameter device configuration
        for input in server_device["inputs"]:
            if input["name"] == "base_dir":
                base_dir = input["value"]
            elif input["name"] == "repetitions_experiment":
                repetitions = input["value"]
            elif input["name"] == "max_targets":
                max_targets = input["value"]
            elif input["name"] == "query_length":
                query_len = input["value"]
        #Specify the path for the policies
        out_dir = Path(base_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        original = str(out_dir / "policies.txt")
        share0   = str(out_dir / "policies.share0.txt")
        share1   = str(out_dir / "policies.share1.txt")

        # Generate the policies
        gen = GeneratePolicies(input_path="tmp\\")
        gen.generate_experiment(
            repetitions=repetitions,
            max_targets=max_targets,
            query_length=query_len,
            original_policy_path=original,
            share0_policy_path=share0,
            share1_policy_path=share1,
        )
       
        return experiment

@register_measurement("daas.server_time")
class MeasureServer(Measurement):
   
    def prepare(self):
        # Enable the measurement of server time by setting a config option.
        #self._device.copy_to('time_enable', '1', is_file=False)
        return

    def during_run(self):
        # Nothing to do.
        return

    def after_run(self):
        # Nothing to do, built into the server.
        return

    def get_measurement(self, output_path):
        try:

            return True
        except Exception as e:
            print(f"Error retrieving time measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the time measurement as a string.
        :return: The time measurement as a string.
        """
        results = self._config.copy()
        return results

@register_measurement("daas.client_time")
class MeasureClient(Measurement):
    def prepare(self):
        # Enable the measurement of server time by setting a config option.
        #self._device.copy_to('time_enable', '1', is_file=False)
        return

    def during_run(self):
        # Nothing to do.
        return

    def after_run(self):
        # Nothing to do, built into the server.
        return

    def get_measurement(self, output_path):
        try:
            # Retrieve the time measurement from the device.

            return True
        except Exception as e:
            print(f"Error retrieving time measurement: {e}")
            return False

    def get_clean_output(self, output_path):
        """
        Returns the time measurement as a string.
        :return: The time measurement as a string.
        """
        results = self._config.copy()
        return results
