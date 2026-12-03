from unittest.mock import MagicMock, call, patch
from datetime import datetime, timezone

import pytest

from botocore.exceptions import NoRegionError
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.resource_service import ResourceService

from backend.aws.config import AWS_REGION

client = TestClient(app)


@patch("backend.app.services.resource_service.boto3.client")
def test_resource_service_initializes_aws_clients(mock_boto_client):
    service = ResourceService()

    assert service.ec2 == mock_boto_client.return_value
    assert service.rds == mock_boto_client.return_value
    assert service.s3 == mock_boto_client.return_value

    assert mock_boto_client.call_count == 3
    assert mock_boto_client.call_args_list == [
        call("ec2", region_name=AWS_REGION),
        call("rds", region_name=AWS_REGION),
        call("s3", region_name=AWS_REGION),
    ]


@patch("backend.app.services.resource_service.boto3.client")
def test_resource_service_stops_initializing_clients_when_rds_fails(
    mock_boto_client,
):
    mock_boto_client.side_effect = [MagicMock(), NoRegionError()]

    with pytest.raises(NoRegionError):
        ResourceService()

    assert mock_boto_client.call_count == 2
    assert mock_boto_client.call_args_list == [
        call("ec2", region_name=AWS_REGION),
        call("rds", region_name=AWS_REGION),
    ]


@patch("backend.app.services.resource_service.boto3.client")
def test_resource_service_stops_initializing_clients_when_s3_fails(
    mock_boto_client,
):
    mock_boto_client.side_effect = [
        MagicMock(),
        MagicMock(),
        NoRegionError(),
    ]

    with pytest.raises(NoRegionError):
        ResourceService()

    assert mock_boto_client.call_count == 3
    assert mock_boto_client.call_args_list == [
        call("ec2", region_name=AWS_REGION),
        call("rds", region_name=AWS_REGION),
        call("s3", region_name=AWS_REGION),
    ]


@patch("backend.app.api.router.ResourceService")
def test_ec2_resources(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.get_ec2_instances.return_value = [
        {
            "instance_id": "i-1234567890abcdef0",
            "instance_type": "t3.micro",
            "state": "running",
            "private_ip": "10.0.1.10",
            "public_ip": "203.0.113.10",
        }
    ]

    response = client.get("/api/v1/resources/ec2")

    assert response.status_code == 200
    assert response.json() == {
        "resources": [
            {
                "instance_id": "i-1234567890abcdef0",
                "instance_type": "t3.micro",
                "state": "running",
                "private_ip": "10.0.1.10",
                "public_ip": "203.0.113.10",
            }
        ]
    }

    mock_service.get_ec2_instances.assert_called_once()


@patch("backend.app.api.router.ResourceService")
def test_rds_resources(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.get_rds_instances.return_value = [
        {
            "db_instance_identifier": "cloudops-db",
            "engine": "postgres",
            "status": "available",
            "instance_class": "db.t3.micro",
            "endpoint": None,
        }
    ]

    response = client.get("/api/v1/resources/rds")

    assert response.status_code == 200
    assert response.json() == {
        "resources": [
            {
                "db_instance_identifier": "cloudops-db",
                "engine": "postgres",
                "status": "available",
                "instance_class": "db.t3.micro",
                "endpoint": None,
            }
        ]
    }

    mock_service.get_rds_instances.assert_called_once()


@patch("backend.app.api.router.ResourceService")
def test_s3_resources(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.get_s3_buckets.return_value = [
        {
            "name": "securesync-iot-387512137867",
            "creation_date": "2026-08-20T12:04:00+00:00",
        }
    ]

    response = client.get("/api/v1/resources/s3")

    assert response.status_code == 200
    assert response.json() == {
        "resources": [
            {
                "name": "securesync-iot-387512137867",
                "creation_date": "2026-08-20T12:04:00+00:00",
            }
        ]
    }

    mock_service.get_s3_buckets.assert_called_once()


@patch("backend.app.api.router.ResourceService")
def test_s3_resources_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.get_s3_buckets.side_effect = RuntimeError(
        "Unable to retrieve S3 resources"
    )

    response = client.get("/api/v1/resources/s3")

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to retrieve S3 resources",
    }

    mock_service.get_s3_buckets.assert_called_once()


@patch("backend.app.api.router.ResourceService")
def test_rds_resources_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.get_rds_instances.side_effect = RuntimeError(
        "Unable to retrieve RDS resources"
    )

    response = client.get("/api/v1/resources/rds")

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to retrieve RDS resources",
    }

    mock_service.get_rds_instances.assert_called_once()


@patch("backend.app.api.router.ResourceService")
def test_ec2_resources_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.get_ec2_instances.side_effect = RuntimeError(
        "Unable to retrieve EC2 resources"
    )

    response = client.get("/api/v1/resources/ec2")

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to retrieve EC2 resources",
    }

    mock_service.get_ec2_instances.assert_called_once()


@patch("backend.app.services.resource_service.boto3.client")
def test_start_ec2_instance(mock_boto_client):
    mock_ec2 = MagicMock()

    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    service = ResourceService()

    result = service.start_ec2_instance("i-1234567890abcdef0")

    mock_ec2.start_instances.assert_called_once_with(
        InstanceIds=["i-1234567890abcdef0"]
    )

    assert result == {
        "instance_id": "i-1234567890abcdef0",
        "action": "start",
        "status": "initiated",
    }


@patch("backend.app.services.resource_service.boto3.client")
def test_stop_ec2_instance(mock_boto_client):
    mock_ec2 = MagicMock()

    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    service = ResourceService()

    result = service.stop_ec2_instance("i-1234567890abcdef0")

    mock_ec2.stop_instances.assert_called_once_with(
        InstanceIds=["i-1234567890abcdef0"]
    )

    assert result == {
        "instance_id": "i-1234567890abcdef0",
        "action": "stop",
        "status": "initiated",
    }


@patch("backend.app.services.resource_service.boto3.client")
def test_reboot_ec2_instance(mock_boto_client):
    mock_ec2 = MagicMock()

    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    service = ResourceService()

    result = service.reboot_ec2_instance("i-1234567890abcdef0")

    mock_ec2.reboot_instances.assert_called_once_with(
        InstanceIds=["i-1234567890abcdef0"]
    )

    assert result == {
        "instance_id": "i-1234567890abcdef0",
        "action": "reboot",
        "status": "initiated",
    }


@patch("backend.app.services.resource_service.boto3.client")
def test_start_rds_instance(mock_boto_client):
    mock_rds = MagicMock()

    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    service = ResourceService()

    result = service.start_rds_instance("cloudops-db")

    mock_rds.start_db_instance.assert_called_once_with(
        DBInstanceIdentifier="cloudops-db"
    )

    assert result == {
        "db_instance_identifier": "cloudops-db",
        "action": "start",
        "status": "initiated",
    }


@patch("backend.app.services.resource_service.boto3.client")
def test_stop_rds_instance(mock_boto_client):
    mock_rds = MagicMock()

    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    service = ResourceService()

    result = service.stop_rds_instance("cloudops-db")

    mock_rds.stop_db_instance.assert_called_once_with(
        DBInstanceIdentifier="cloudops-db"
    )

    assert result == {
        "db_instance_identifier": "cloudops-db",
        "action": "stop",
        "status": "initiated",
    }


@patch("backend.app.services.resource_service.boto3.client")
def test_reboot_rds_instance(mock_boto_client):
    mock_rds = MagicMock()

    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    service = ResourceService()

    result = service.reboot_rds_instance("cloudops-db")

    mock_rds.reboot_db_instance.assert_called_once_with(
        DBInstanceIdentifier="cloudops-db"
    )

    assert result == {
        "db_instance_identifier": "cloudops-db",
        "action": "reboot",
        "status": "initiated",
    }


@patch("backend.app.api.router.ResourceService")
def test_start_ec2_instance_api(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.start_ec2_instance.return_value = {
        "instance_id": "i-1234567890abcdef0",
        "action": "start",
        "status": "initiated",
    }

    response = client.post(
        "/api/v1/resources/ec2/i-1234567890abcdef0/start"
    )

    assert response.status_code == 200
    assert response.json() == {
        "instance_id": "i-1234567890abcdef0",
        "action": "start",
        "status": "initiated",
    }

    mock_service.start_ec2_instance.assert_called_once_with(
        "i-1234567890abcdef0"
    )


@patch("backend.app.api.router.ResourceService")
def test_stop_ec2_instance_api(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.stop_ec2_instance.return_value = {
        "instance_id": "i-1234567890abcdef0",
        "action": "stop",
        "status": "initiated",
    }

    response = client.post(
        "/api/v1/resources/ec2/i-1234567890abcdef0/stop"
    )

    assert response.status_code == 200
    assert response.json() == {
        "instance_id": "i-1234567890abcdef0",
        "action": "stop",
        "status": "initiated",
    }

    mock_service.stop_ec2_instance.assert_called_once_with(
        "i-1234567890abcdef0"
    )


@patch("backend.app.api.router.ResourceService")
def test_reboot_ec2_instance_api(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.reboot_ec2_instance.return_value = {
        "instance_id": "i-1234567890abcdef0",
        "action": "reboot",
        "status": "initiated",
    }

    response = client.post(
        "/api/v1/resources/ec2/i-1234567890abcdef0/reboot"
    )

    assert response.status_code == 200
    assert response.json() == {
        "instance_id": "i-1234567890abcdef0",
        "action": "reboot",
        "status": "initiated",
    }

    mock_service.reboot_ec2_instance.assert_called_once_with(
        "i-1234567890abcdef0"
    )


@patch("backend.app.api.router.ResourceService")
def test_start_ec2_instance_api_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.start_ec2_instance.side_effect = RuntimeError(
        "AWS_ACCESS_KEY_ID=SHOULD_NOT_LEAK internal AWS failure"
    )

    response = client.post(
        "/api/v1/resources/ec2/i-1234567890abcdef0/start"
    )

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to start EC2 instance",
    }

    mock_service.start_ec2_instance.assert_called_once_with(
        "i-1234567890abcdef0"
    )


@patch("backend.app.api.router.ResourceService")
def test_stop_ec2_instance_api_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.stop_ec2_instance.side_effect = RuntimeError(
        "AWS_SECRET_ACCESS_KEY=SHOULD_NOT_LEAK internal AWS failure"
    )

    response = client.post(
        "/api/v1/resources/ec2/i-1234567890abcdef0/stop"
    )

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to stop EC2 instance",
    }

    mock_service.stop_ec2_instance.assert_called_once_with(
        "i-1234567890abcdef0"
    )


@patch("backend.app.api.router.ResourceService")
def test_reboot_ec2_instance_api_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.reboot_ec2_instance.side_effect = RuntimeError(
        "Internal EC2 failure: sensitive AWS details"
    )

    response = client.post(
        "/api/v1/resources/ec2/i-1234567890abcdef0/reboot"
    )

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to reboot EC2 instance",
    }

    mock_service.reboot_ec2_instance.assert_called_once_with(
        "i-1234567890abcdef0"
    )


@patch("backend.app.api.router.ResourceService")
def test_start_rds_instance_api(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.start_rds_instance.return_value = {
        "db_instance_identifier": "cloudops-db",
        "action": "start",
        "status": "initiated",
    }

    response = client.post(
        "/api/v1/resources/rds/cloudops-db/start"
    )

    assert response.status_code == 200
    assert response.json() == {
        "db_instance_identifier": "cloudops-db",
        "action": "start",
        "status": "initiated",
    }

    mock_service.start_rds_instance.assert_called_once_with(
        "cloudops-db"
    )


@patch("backend.app.api.router.ResourceService")
def test_stop_rds_instance_api(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.stop_rds_instance.return_value = {
        "db_instance_identifier": "cloudops-db",
        "action": "stop",
        "status": "initiated",
    }

    response = client.post(
        "/api/v1/resources/rds/cloudops-db/stop"
    )

    assert response.status_code == 200
    assert response.json() == {
        "db_instance_identifier": "cloudops-db",
        "action": "stop",
        "status": "initiated",
    }

    mock_service.stop_rds_instance.assert_called_once_with(
        "cloudops-db"
    )


@patch("backend.app.api.router.ResourceService")
def test_reboot_rds_instance_api(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.reboot_rds_instance.return_value = {
        "db_instance_identifier": "cloudops-db",
        "action": "reboot",
        "status": "initiated",
    }

    response = client.post(
        "/api/v1/resources/rds/cloudops-db/reboot"
    )

    assert response.status_code == 200
    assert response.json() == {
        "db_instance_identifier": "cloudops-db",
        "action": "reboot",
        "status": "initiated",
    }

    mock_service.reboot_rds_instance.assert_called_once_with(
        "cloudops-db"
    )


@patch("backend.app.api.router.ResourceService")
def test_start_rds_instance_api_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.start_rds_instance.side_effect = RuntimeError(
        "AWS_ACCESS_KEY_ID=SHOULD_NOT_LEAK internal RDS failure"
    )

    response = client.post(
        "/api/v1/resources/rds/cloudops-db/start"
    )

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to start RDS instance",
    }

    mock_service.start_rds_instance.assert_called_once_with(
        "cloudops-db"
    )


@patch("backend.app.api.router.ResourceService")
def test_stop_rds_instance_api_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.stop_rds_instance.side_effect = RuntimeError(
        "AWS_SECRET_ACCESS_KEY=SHOULD_NOT_LEAK internal RDS failure"
    )

    response = client.post(
        "/api/v1/resources/rds/cloudops-db/stop"
    )

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to stop RDS instance",
    }

    mock_service.stop_rds_instance.assert_called_once_with(
        "cloudops-db"
    )


@patch("backend.app.api.router.ResourceService")
def test_reboot_rds_instance_api_error(mock_resource_service):
    mock_service = mock_resource_service.return_value

    mock_service.reboot_rds_instance.side_effect = RuntimeError(
        "Internal RDS failure: sensitive AWS details"
    )

    response = client.post(
        "/api/v1/resources/rds/cloudops-db/reboot"
    )

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to reboot RDS instance",
    }

    mock_service.reboot_rds_instance.assert_called_once_with(
        "cloudops-db"
    )


@patch("backend.app.services.resource_service.boto3.client")
def test_start_rds_instance_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_rds = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    mock_rds.start_db_instance.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidDBInstanceState",
                "Message": "DB instance cannot be started",
            }
        },
        "StartDBInstance",
    )

    service = ResourceService()

    try:
        service.start_rds_instance("cloudops-db")
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to start RDS instance"


@patch("backend.app.services.resource_service.boto3.client")
def test_stop_rds_instance_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_rds = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    mock_rds.stop_db_instance.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidDBInstanceState",
                "Message": "DB instance cannot be stopped",
            }
        },
        "StopDBInstance",
    )

    service = ResourceService()

    try:
        service.stop_rds_instance("cloudops-db")
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to stop RDS instance"


@patch("backend.app.services.resource_service.boto3.client")
def test_reboot_rds_instance_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_rds = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    mock_rds.reboot_db_instance.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidDBInstanceState",
                "Message": "DB instance cannot be rebooted",
            }
        },
        "RebootDBInstance",
    )

    service = ResourceService()

    try:
        service.reboot_rds_instance("cloudops-db")
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to reboot RDS instance"


@patch("backend.app.services.resource_service.boto3.client")
def test_start_ec2_instance_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_ec2 = MagicMock()
    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    mock_ec2.start_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidInstanceID.NotFound",
                "Message": "EC2 instance was not found",
            }
        },
        "StartInstances",
    )

    service = ResourceService()

    try:
        service.start_ec2_instance("i-1234567890abcdef0")
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to start EC2 instance"


@patch("backend.app.services.resource_service.boto3.client")
def test_stop_ec2_instance_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_ec2 = MagicMock()
    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    mock_ec2.stop_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidInstanceID.NotFound",
                "Message": "EC2 instance was not found",
            }
        },
        "StopInstances",
    )

    service = ResourceService()

    try:
        service.stop_ec2_instance("i-1234567890abcdef0")
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to stop EC2 instance"


@patch("backend.app.services.resource_service.boto3.client")
def test_reboot_ec2_instance_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_ec2 = MagicMock()
    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    mock_ec2.reboot_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidInstanceID.NotFound",
                "Message": "EC2 instance was not found",
            }
        },
        "RebootInstances",
    )

    service = ResourceService()

    try:
        service.reboot_ec2_instance("i-1234567890abcdef0")
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to reboot EC2 instance"


@patch("backend.app.services.resource_service.boto3.client")
def test_get_ec2_instances_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_ec2 = MagicMock()
    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]
    mock_ec2.describe_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "UnauthorizedOperation",
                "Message": "Not authorized",
            }
        },
        "DescribeInstances",
    )

    service = ResourceService()

    try:
        service.get_ec2_instances()
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to retrieve EC2 resources"
        assert isinstance(exc.__cause__, ClientError)


@patch("backend.app.services.resource_service.boto3.client")
def test_get_rds_instances_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_rds = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]
    mock_rds.describe_db_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Not authorized",
            }
        },
        "DescribeDBInstances",
    )

    service = ResourceService()

    try:
        service.get_rds_instances()
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to retrieve RDS resources"
        assert isinstance(exc.__cause__, ClientError)


@patch("backend.app.services.resource_service.boto3.client")
def test_get_s3_buckets_error(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_s3 = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        MagicMock(),
        mock_s3,
    ]
    mock_s3.list_buckets.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Not authorized",
            }
        },
        "ListBuckets",
    )

    service = ResourceService()

    try:
        service.get_s3_buckets()
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert str(exc) == "Unable to retrieve S3 resources"
        assert isinstance(exc.__cause__, ClientError)


# ==========================================================
# NEW TESTS: Invalid AWS credentials (InvalidClientTokenId)
# ==========================================================

@patch("backend.app.services.resource_service.boto3.client")
def test_get_ec2_instances_invalid_credentials(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_ec2 = MagicMock()
    mock_boto_client.side_effect = [
        mock_ec2,
        MagicMock(),
        MagicMock(),
    ]

    mock_ec2.describe_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidClientTokenId",
                "Message": "The security token included in the request is invalid",
            }
        },
        "DescribeInstances",
    )

    service = ResourceService()

    with pytest.raises(RuntimeError) as exc:
        service.get_ec2_instances()

    assert str(exc.value) == "Unable to retrieve EC2 resources"
    assert isinstance(exc.value.__cause__, ClientError)
    assert "InvalidClientTokenId" not in str(exc.value)


@patch("backend.app.services.resource_service.boto3.client")
def test_get_rds_instances_invalid_credentials(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_rds = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        mock_rds,
        MagicMock(),
    ]

    mock_rds.describe_db_instances.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidClientTokenId",
                "Message": "The security token included in the request is invalid",
            }
        },
        "DescribeDBInstances",
    )

    service = ResourceService()

    with pytest.raises(RuntimeError) as exc:
        service.get_rds_instances()

    assert str(exc.value) == "Unable to retrieve RDS resources"
    assert isinstance(exc.value.__cause__, ClientError)
    assert "InvalidClientTokenId" not in str(exc.value)


@patch("backend.app.services.resource_service.boto3.client")
def test_get_s3_buckets_invalid_credentials(mock_boto_client):
    from botocore.exceptions import ClientError

    mock_s3 = MagicMock()
    mock_boto_client.side_effect = [
        MagicMock(),
        MagicMock(),
        mock_s3,
    ]

    mock_s3.list_buckets.side_effect = ClientError(
        {
            "Error": {
                "Code": "InvalidClientTokenId",
                "Message": "The security token included in the request is invalid",
            }
        },
        "ListBuckets",
    )

    service = ResourceService()

    with pytest.raises(RuntimeError) as exc:
        service.get_s3_buckets()

    assert str(exc.value) == "Unable to retrieve S3 resources"
    assert isinstance(exc.value.__cause__, ClientError)
    assert "InvalidClientTokenId" not in str(exc.value)


@patch("backend.app.api.router.ResourceService")
def test_ec2_resources_initialization_error(mock_resource_service):
    mock_resource_service.side_effect = NoRegionError()

    response = client.get("/api/v1/resources/ec2")

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to retrieve EC2 resources",
    }


@patch("backend.app.api.router.ResourceService")
def test_rds_resources_initialization_error(mock_resource_service):
    mock_resource_service.side_effect = NoRegionError()

    response = client.get("/api/v1/resources/rds")

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to retrieve RDS resources",
    }


@patch("backend.app.api.router.ResourceService")
def test_s3_resources_initialization_error(mock_resource_service):
    mock_resource_service.side_effect = NoRegionError()

    response = client.get("/api/v1/resources/s3")

    assert response.status_code == 500
    assert response.json() == {
        "status": "error",
        "message": "Unable to retrieve S3 resources",
    }

@patch("backend.app.services.resource_service.boto3.client")
def test_get_ec2_instances(mock_boto_client):
    mock_ec2 = MagicMock()
    mock_rds = MagicMock()
    mock_s3 = MagicMock()

    mock_boto_client.side_effect = [mock_ec2, mock_rds, mock_s3]

    mock_ec2.describe_instances.return_value = {
        "Reservations": [
            {
                "Instances": [
                    {
                        "InstanceId": "i-1234567890abcdef0",
                        "InstanceType": "t3.micro",
                        "State": {"Name": "running"},
                        "PrivateIpAddress": "10.0.0.10",
                        "PublicIpAddress": "54.1.2.3",
                    }
                ]
            }
        ]
    }

    service = ResourceService()

    assert service.get_ec2_instances() == [
        {
            "instance_id": "i-1234567890abcdef0",
            "instance_type": "t3.micro",
            "state": "running",
            "private_ip": "10.0.0.10",
            "public_ip": "54.1.2.3",
        }
    ]


@patch("backend.app.services.resource_service.boto3.client")
def test_get_rds_instances(mock_boto_client):
    mock_ec2 = MagicMock()
    mock_rds = MagicMock()
    mock_s3 = MagicMock()

    mock_boto_client.side_effect = [mock_ec2, mock_rds, mock_s3]

    mock_rds.describe_db_instances.return_value = {
        "DBInstances": [
            {
                "DBInstanceIdentifier": "cloudops-db",
                "Engine": "postgres",
                "DBInstanceStatus": "available",
                "DBInstanceClass": "db.t3.micro",
                "Endpoint": {"Address": "cloudops-db.example.amazonaws.com"},
            }
        ]
    }

    service = ResourceService()

    assert service.get_rds_instances() == [
        {
            "db_instance_identifier": "cloudops-db",
            "engine": "postgres",
            "status": "available",
            "instance_class": "db.t3.micro",
            "endpoint": "cloudops-db.example.amazonaws.com",
        }
    ]


@patch("backend.app.services.resource_service.boto3.client")
def test_get_s3_buckets(mock_boto_client):
    mock_ec2 = MagicMock()
    mock_rds = MagicMock()
    mock_s3 = MagicMock()

    mock_boto_client.side_effect = [mock_ec2, mock_rds, mock_s3]

    creation_date = datetime(
    2026, 11, 19, 10, 0, 0, tzinfo=timezone.utc
)

    mock_s3.list_buckets.return_value = {
        "Buckets": [
            {
                "Name": "cloudops-dashboard-test",
                "CreationDate": creation_date,
            }
        ]
    }

    service = ResourceService()

    assert service.get_s3_buckets() == [
        {
            "name": "cloudops-dashboard-test",
            "creation_date": creation_date,
        }
    ]
