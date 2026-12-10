import re


STALE_TEMPERATURE_SECONDS = 3 * 60 * 60


def collect_added_device_entities(
    template_list,
    binary_sensor_list,
    switch_list,
    cover_list,
    lock_list,
    event_list,
    light_list,
):
  added_device_entities = []

  for entity_dict in template_list:
    configured = False
    for key, value in entity_dict.items():
      if key == "configured":
        configured = value

    for key, value in entity_dict.items():
      entity_type = key
      entity_data_list = value

      if key != "trigger":
        if isinstance(entity_data_list, list) and configured:
          for entity_data in entity_data_list:
            entity_name = entity_data["name"].strip().replace(" ", "_").replace("-", "_").lower()
            if entity_type == "sensor" and re.search(r"(?:^|_)wall_button(?:_\d+)?$", entity_name):
              continue
            formatted_entity_id = f"{entity_type}.{entity_name}"
            added_device_entities.append(formatted_entity_id)

  typed_entity_lists = [
    ("binary_sensor", binary_sensor_list),
    ("switch", switch_list),
    ("cover", cover_list),
    ("lock", lock_list),
    ("event", event_list),
    ("light", light_list),
  ]

  for entity_type, entity_list in typed_entity_lists:
    for entity_dict in entity_list:
      entity_name = entity_dict.get("name")
      configured = entity_dict.get("configured")
      if entity_name and configured:
        formatted_name = entity_name.strip().replace(" ", "_").replace("-", "_").lower()
        formatted_name = re.sub("_$", "", formatted_name)
        added_device_entities.append(f"{entity_type}.{formatted_name}")

  return added_device_entities


def collect_temperature_sensor_entities(template_list):
  temperature_entities = []

  for template in template_list:
    if not isinstance(template, dict) or not template.get("configured", False):
      continue

    for sensor in template.get("sensor", []):
      name = sensor.get("name", "")
      unit = sensor.get("unit_of_measurement")
      identifies_temperature = (
        sensor.get("device_class") == "temperature"
        or "temperature" in name.lower()
      )
      if not name or unit not in ["°C", "℃"] or not identifies_temperature:
        continue

      entity_name = name.strip().replace(" ", "_").replace("-", "_").lower()
      entity_name = re.sub("_+$", "", entity_name)
      temperature_entities.append(f"sensor.{entity_name}")

  return temperature_entities


def build_unavailable_entities_template(added_entities, temperature_entities, attribute=False):
  template = (
    "{% set added_device_entities = " + str(added_entities) + " %}"
    "{% set temperature_entities = " + str(temperature_entities) + " %}"
    "{% set unavailable_states = ['unavailable', 'unknown', 'none', ''] %}"
    "{% set ns = namespace(entities=[]) %}"
    "{% for entity in added_device_entities %}"
    "{% set entity_state = states(entity) %}"
    "{% if entity_state in unavailable_states or ("
    "entity in temperature_entities and is_number(entity_state) and "
    "(as_timestamp(now()) - as_timestamp(states[entity].last_changed)) >= "
    + str(STALE_TEMPERATURE_SECONDS) + ") %}"
    "{% set ns.entities = ns.entities + [entity] %}"
    "{% endif %}"
    "{% endfor %}"
  )

  if attribute:
    return template + "{{ ns.entities | join('\\n') }}"
  return template + "{% if ns.entities %}on{% else %}off{% endif %}"
