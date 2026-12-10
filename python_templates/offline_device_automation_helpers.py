def offline_device_notification_automation(
  automation_room_name,
  room_name,
  device_type,
  offline_device,
  tts_message,
  gateway_power_switch,
  set_service,
):
  return {
    "alias": "ZN-" + automation_room_name + "Notify " + device_type + " Offline Devices " + "-" + room_name,
    "configured": True,
    "trigger": [
      {
        "platform": "state",
        "entity_id": offline_device,
        "to": "unavailable",
        "for": "01:00:00" if device_type == 'Wifi' else "00:03:00" # Zigbee devices are more stable than Wifi devices, so we can wait for a longer time before sending notification
      }
    ],
    "action": [
      {
        "service": "script.notify_alexa_speakers_and_phones",
        "data": {
          "tts_message": tts_message + " Offline device: " + offline_device,
          "notify_tai": "yes"
        }
      }
      ] + ([
        set_service(gateway_power_switch, "off"),
        {"delay": "00:00:03"},
        set_service(gateway_power_switch, "on")
      ] if gateway_power_switch != 'N/A' else [])
  }
