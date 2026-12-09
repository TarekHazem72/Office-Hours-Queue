Feature: Queue monitoring
  As a student
  I want to know my position and waiting time
  So that I can plan my time

  Scenario: Calculate waiting time
    Given the student's queue position is 3
    And the average service time is 5 minutes
    When the system calculates the estimated waiting time
    Then the estimated waiting time is 15 minutes

  Scenario: Student is first in the queue
    Given the student's queue position is 1
    And the average service time is 5 minutes
    When the system calculates the estimated waiting time
    Then the estimated waiting time is 5 minutes
