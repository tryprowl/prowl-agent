# Tutor Booking

A small Flask app a maths tutor uses so parents can book weekly lessons.
`flask --app app run`, then open http://localhost:5000.

Parents see the free slots for the next two weeks, book one with their child's
name, and can cancel a booking from the confirmation page.

**Release:** depends on a parent booking a free slot and nobody else being able
to book that same slot afterwards.
