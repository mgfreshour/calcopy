import sys
import time
import datetime
from Foundation import NSDate
from EventKit import EKEvent, EKEventStore, EKEntityTypeEvent

def get_nsdate(dt):
    """Convert Python datetime to NSDate"""
    return NSDate.dateWithTimeIntervalSince1970_(dt.timestamp())

def list_calendars(store):
    calendars = store.calendarsForEntityType_(EKEntityTypeEvent)
    print("📘 Available Calendars:")
    for cal in calendars:
        print(f"- Name: {cal.title()}")

def find_calendar_by_name(store, name):
    """Find calendar by name instead of ID"""
    calendars = store.calendarsForEntityType_(EKEntityTypeEvent)
    if not calendars:
        print("❌ No calendars found.")
        return None
    for cal in calendars:
        if cal.title() == name:
            return cal
    return None

def cleanup_copied_events(store, calendar):
    """Remove all previously copied events from target calendar"""
    now = datetime.datetime.now()
    one_year_ago = now - datetime.timedelta(days=365)
    one_year_later = now + datetime.timedelta(days=365)
    
    start_date = get_nsdate(one_year_ago)
    end_date = get_nsdate(one_year_later)
    
    predicate = store.predicateForEventsWithStartDate_endDate_calendars_(
        start_date, end_date, [calendar]
    )
    
    events = store.eventsMatchingPredicate_(predicate)
    deleted_count = 0
    
    for event in events:
        if event.title().startswith("Copy:"):
            success, error = store.removeEvent_span_error_(event, 0, None)
            if success:
                deleted_count += 1
            else:
                print(f"❌ Failed to delete event: {error}")
    
    if deleted_count > 0:
        print(f"🗑️ Removed {deleted_count} previously copied events")

def copy_events(store, source_name, target_name):
    now = datetime.datetime.now()
    one_week_later = now + datetime.timedelta(days=7)
    start_date = get_nsdate(now)
    end_date = get_nsdate(one_week_later)

    source_calendar = find_calendar_by_name(store, source_name)
    target_calendar = find_calendar_by_name(store, target_name)

    if not source_calendar or not target_calendar:
        print(f"❌ Invalid source or target calendar name. {source_calendar} or {target_calendar}")
        return

    # First cleanup existing copied events
    cleanup_copied_events(store, target_calendar)

    predicate = store.predicateForEventsWithStartDate_endDate_calendars_(
        start_date, end_date, [source_calendar]
    )

    events = store.eventsMatchingPredicate_(predicate)
    print(f"📂 Copying {len(events)} event(s) from '{source_calendar.title()}' to '{target_calendar.title()}'")

    status_tentative = 1
    status_attending = 2
    status_declined = 3

    for event in events:
        # Skip if the event is declined by the current user
        attendees = getattr(event, 'attendees', None)
        if attendees:
            for attendee in attendees():
                # Check if this attendee is the current user
                if hasattr(attendee, 'isCurrentUser') and attendee.isCurrentUser():
                    if attendee.participantStatus() != status_attending:
                        break
            else:
                # Only copy if not skipped
                new_event = EKEvent.eventWithEventStore_(store)
                new_event.setTitle_(f"Copy: {event.title()}")
                new_event.setStartDate_(event.startDate())
                new_event.setEndDate_(event.endDate())
                new_event.setCalendar_(target_calendar)

                print(f"📋 Copying event: {event.title()} at {event.startDate().descriptionWithLocale_(None)}")

                success, error = store.saveEvent_span_error_(new_event, 0, None)
                if not success:
                    print(f"❌ Failed to copy event: {error}")
                continue
            continue  # If break was hit, skip copying
        else:
            # No attendees, just copy
            new_event = EKEvent.eventWithEventStore_(store)
            new_event.setTitle_(f"Copy: {event.title()}")
            new_event.setStartDate_(event.startDate())
            new_event.setEndDate_(event.endDate())
            new_event.setCalendar_(target_calendar)

            print(f"📋 Copying event: {event.title()} at {event.startDate().descriptionWithLocale_(None)}")

            success, error = store.saveEvent_span_error_(new_event, 0, None)
            if not success:
                print(f"❌ Failed to copy event: {error}")

def request_access(store):
    access_granted = False
    def handler(granted, error):
        if not granted:
            print("❌ Access to Calendar not granted.")
            exit(1)
        else:
            print("✅ Access to Calendar granted.")
            nonlocal access_granted
            access_granted = True
    store.requestAccessToEntityType_completion_(EKEntityTypeEvent, handler)
    sleeptime = 0.1
    while not access_granted:
        time.sleep(sleeptime)
        sleeptime *= 2


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py list")
        print("  python main.py copy <source_calendar_name> <target_calendar_name>")
        sys.exit(1)

    operation = sys.argv[1]
    store = EKEventStore.alloc().init()
    request_access(store)

    if operation == "list":
        list_calendars(store)
    elif operation == "copy":
        if len(sys.argv) != 4:
            print("Usage: python main.py copy <source_calendar_name> <target_calendar_name>")
            sys.exit(1)
        source_name = sys.argv[2]
        target_name = sys.argv[3]
        copy_events(store, source_name, target_name)
    else:
        print(f"Unknown operation: {operation}")

if __name__ == "__main__":
    main()
