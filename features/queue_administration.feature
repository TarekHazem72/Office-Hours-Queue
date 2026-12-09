Feature: Queue administration
  As an instructor
  I want to call the next student and mark them done
  So that the queue keeps moving

  Scenario: Instructor calls the next student
    Given there are students waiting in the queue
    When the instructor selects Call Next
    Then the first waiting student becomes Called
    And the student is notified of their status

  Scenario: Instructor calls next when queue is empty
    Given there are no students waiting
    When the instructor selects Call Next
    Then the system indicates that the queue is empty
