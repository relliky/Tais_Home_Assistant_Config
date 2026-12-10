import os
import sys
import unittest


SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import unavailable_entity_builder


class UnavailableEntityBuilderTest(unittest.TestCase):
    def test_collect_added_device_entities(self):
        entities = unavailable_entity_builder.collect_added_device_entities(
            template_list=[
                {
                    "sensor": [
                        {"name": "Master Temperature"},
                        {"name": "Kitchen Wall Button"},
                        {"name": "Master Room Wall Button 2"},
                        {"name": "Kitchen Wall Button Battery"},
                    ],
                    "binary_sensor": [
                        {"name": "Master Motion"},
                        {"name": "Kitchen Wall Button Single Click"},
                    ],
                    "trigger": [{"platform": "state"}],
                    "configured": True,
                },
                {
                    "sensor": [
                        {"name": "Ignored Sensor"},
                    ],
                    "configured": False,
                },
            ],
            binary_sensor_list=[
                {"name": "Room Occupancy-", "configured": True},
                {"name": "Ignored Binary", "configured": False},
            ],
            switch_list=[{"name": "Fan Switch", "configured": True}],
            cover_list=[{"name": "Main Cover", "configured": True}],
            lock_list=[{"name": "Door Lock", "configured": True}],
            event_list=[{"name": "Button Event", "configured": True}],
            light_list=[{"name": "Ceiling Light", "configured": True}],
        )

        self.assertEqual(
            entities,
            [
                "sensor.master_temperature",
                "sensor.kitchen_wall_button_battery",
                "binary_sensor.master_motion",
                "binary_sensor.kitchen_wall_button_single_click",
                "binary_sensor.room_occupancy",
                "switch.fan_switch",
                "cover.main_cover",
                "lock.door_lock",
                "event.button_event",
                "light.ceiling_light",
            ],
        )

    def test_collect_temperature_sensor_entities(self):
        entities = unavailable_entity_builder.collect_temperature_sensor_entities(
            [
                {
                    "sensor": [
                        {
                            "name": "Study Temperature Sensor",
                            "unit_of_measurement": "°C",
                        },
                        {
                            "name": "Living Room Temperature Sensor 1",
                            "unit_of_measurement": "°C",
                        },
                        {
                            "name": "Kitchen Probe",
                            "unit_of_measurement": "°C",
                            "device_class": "temperature",
                        },
                        {
                            "name": "Kitchen Tado Availability",
                            "unit_of_measurement": "°C",
                        },
                        {
                            "name": "Study Humidity Sensor",
                            "unit_of_measurement": "%",
                        },
                    ],
                    "configured": True,
                },
                {
                    "sensor": [
                        {
                            "name": "Disabled Temperature Sensor",
                            "unit_of_measurement": "°C",
                        },
                    ],
                    "configured": False,
                },
            ]
        )

        self.assertEqual(
            entities,
            [
                "sensor.study_temperature_sensor",
                "sensor.living_room_temperature_sensor_1",
                "sensor.kitchen_probe",
            ],
        )

    def test_unavailable_templates_flag_only_stale_numeric_temperature_values(self):
        added_entities = [
            "sensor.study_temperature_sensor",
            "sensor.study_temperature_sensor_battery",
            "switch.study_wall_switch",
        ]
        temperature_entities = ["sensor.study_temperature_sensor"]

        state_template = unavailable_entity_builder.build_unavailable_entities_template(
            added_entities,
            temperature_entities,
        )
        value_template = unavailable_entity_builder.build_unavailable_entities_template(
            added_entities,
            temperature_entities,
            attribute=True,
        )

        for template in [state_template, value_template]:
            with self.subTest(template=template):
                self.assertIn("is_number(entity_state)", template)
                self.assertIn("states[entity].last_changed", template)
                self.assertIn("as_timestamp(now())", template)
                self.assertIn(">= 10800", template)
                self.assertIn("entity_state in unavailable_states", template)

        self.assertIn("{% if ns.entities %}on{% else %}off{% endif %}", state_template)
        self.assertIn("{{ ns.entities | join('\\n') }}", value_template)


if __name__ == "__main__":
    unittest.main()
