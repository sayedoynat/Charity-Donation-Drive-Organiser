Feature: Charity donation drive management and pledges
  As a donor, organiser, or collection-point volunteer
  I want donation pledges and receipts to be tracked accurately
  So that donation drives reflect reliable progress.

  Background:
    Given a donation drive "Winter Clothes Drive" is open
    And the drive needs 10 winter coats
    And the drive has an active collection point "Main Hall"

  Scenario: Donor submits a valid pledge
    Given 6 winter coats have already been pledged
    When a donor named "Mona" with phone "01000000000" pledges 2 winter coats
    And selects collection point "Main Hall"
    Then the pledge is saved successfully
    And the pledge is associated with Mona's name and phone number
    And the remaining target quantity is 2

  Scenario: Reject a pledge that exceeds the remaining target
    Given 8 winter coats have already been pledged
    When a donor named "Mona" with phone "01000000000" pledges 3 winter coats
    Then the pledge is rejected
    And the system explains that only 2 winter coats remain
    And the pledged quantity remains 8

  Scenario: Reject a non-positive pledge quantity
    When a donor named "Mona" with phone "01000000000" pledges 0 winter coats
    Then the pledge is rejected
    And the pledged quantity is unchanged

  Scenario: Confirm a partial receipt
    Given a donor has pledged 4 winter coats
    And 1 winter coat has already been received for that pledge
    When a volunteer confirms receipt of 2 more winter coats
    Then the received quantity for the pledge is 3
    And the pledge remains pending for 1 winter coat

  Scenario: Reject a received quantity above the outstanding pledge
    Given a donor has pledged 4 winter coats
    And 2 winter coats have already been received for that pledge
    When a volunteer tries to confirm receipt of 3 more winter coats
    Then the receipt is rejected
    And the received quantity remains 2

  Scenario: Only confirmed receipts count toward actual progress
    Given 8 winter coats have been pledged
    And 3 winter coats have been confirmed as received
    When a donor views the donation drive progress
    Then the pledged quantity is displayed as 8
    And the received quantity is displayed as 3
    And actual progress is calculated from 3 received winter coats out of 10

  Scenario: Closed drives do not accept new pledges
    Given the donation drive is closed
    When a donor attempts to pledge 1 winter coat
    Then the pledge is rejected
    And existing pledges and received quantities remain unchanged

  Scenario: Donor must choose an active collection point
    Given the collection point "Main Hall" is inactive
    When a donor attempts to submit a pledge using "Main Hall"
    Then the pledge is rejected
    And no pledge is saved
