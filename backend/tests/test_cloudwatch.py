
from unittest.mock import patch

from backend.aws.services import get_cloudwatch_alarms


@patch("backend.aws.services.get_cloudwatch_client")
def test_get_cloudwatch_alarms_returns_metric_and_composite_alarms(
    mock_get_cloudwatch_client,
):
    mock_cloudwatch = mock_get_cloudwatch_client.return_value

    mock_cloudwatch.describe_alarms.return_value = {
        "MetricAlarms": [
            {
                "AlarmName": "EC2-CPU-High",
                "StateValue": "ALARM",
                "AlarmDescription": "High CPU utilization",
                "MetricName": "CPUUtilization",
                "Namespace": "AWS/EC2",
                "StateReason": "Threshold exceeded",
            }
        ],
        "CompositeAlarms": [
            {
                "AlarmName": "Production-Alarm",
                "StateValue": "OK",
                "AlarmDescription": "Production status",
                "StateReason": "All alarms OK",
            }
        ],
    }

    result = get_cloudwatch_alarms()

    assert result == [
        {
            "name": "EC2-CPU-High",
            "state": "ALARM",
            "description": "High CPU utilization",
            "metric_name": "CPUUtilization",
            "namespace": "AWS/EC2",
            "state_reason": "Threshold exceeded",
        },
        {
            "name": "Production-Alarm",
            "state": "OK",
            "description": "Production status",
            "metric_name": None,
            "namespace": None,
            "state_reason": "All alarms OK",
        },
    ]

    mock_cloudwatch.describe_alarms.assert_called_once_with()


@patch("backend.aws.services.get_cloudwatch_client")
def test_get_cloudwatch_alarms_handles_multiple_pages(
    mock_get_cloudwatch_client,
):
    mock_cloudwatch = mock_get_cloudwatch_client.return_value

    mock_cloudwatch.describe_alarms.side_effect = [
        {
            "MetricAlarms": [
                {
                    "AlarmName": "Alarm-Page-1",
                    "StateValue": "OK",
                }
            ],
            "CompositeAlarms": [],
            "NextToken": "next-page-token",
        },
        {
            "MetricAlarms": [],
            "CompositeAlarms": [
                {
                    "AlarmName": "Alarm-Page-2",
                    "StateValue": "ALARM",
                }
            ],
        },
    ]

    result = get_cloudwatch_alarms()

    assert result == [
        {
            "name": "Alarm-Page-1",
            "state": "OK",
            "description": None,
            "metric_name": None,
            "namespace": None,
            "state_reason": None,
        },
        {
            "name": "Alarm-Page-2",
            "state": "ALARM",
            "description": None,
            "metric_name": None,
            "namespace": None,
            "state_reason": None,
        },
    ]

    assert mock_cloudwatch.describe_alarms.call_count == 2

    mock_cloudwatch.describe_alarms.assert_any_call()

    mock_cloudwatch.describe_alarms.assert_any_call(
        NextToken="next-page-token"
    )


@patch("backend.aws.services.get_cloudwatch_client")
def test_get_cloudwatch_alarms_returns_empty_list(
    mock_get_cloudwatch_client,
):
    mock_cloudwatch = mock_get_cloudwatch_client.return_value

    mock_cloudwatch.describe_alarms.return_value = {
        "MetricAlarms": [],
        "CompositeAlarms": [],
    }

    result = get_cloudwatch_alarms()

    assert result == []

    mock_cloudwatch.describe_alarms.assert_called_once_with()
