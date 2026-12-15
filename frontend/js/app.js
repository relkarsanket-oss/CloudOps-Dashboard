
/* =========================================
   CloudOps Dashboard - Application JavaScript
   ========================================= */

const API_BASE_URL =
    new URLSearchParams(window.location.search).get("backend") === "kubernetes"
        ? "http://127.0.0.1:8001"
        : "http://127.0.0.1:8000";
let latestCloudWatchAlarms = null;

/* =========================================
   Dashboard Initialization
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {
    initializeDashboard();
});


function initializeDashboard() {
    setupRefreshButton();
    setupNotificationButton();
    setupNavigation();
    setupViewAllLink();
    updateLastUpdatedTime();

    checkBackendHealth();
    loadDashboardResources();
    loadDashboardAlerts();
}


/* =========================================
   Refresh Dashboard
   ========================================= */

function updateAlertIndicators(alarms) {
    const alertCount =
        document.querySelector(".alert-count");

    const notificationDot =
        document.querySelector(".notification-dot");

    if (!Array.isArray(alarms)) {
        if (alertCount) {
            alertCount.hidden = true;
        }

        if (notificationDot) {
            notificationDot.hidden = true;
        }

        return;
    }

    const activeAlarmCount = alarms.filter(alarm =>
        String(alarm?.state || "").toUpperCase() === "ALARM"
    ).length;

    if (alertCount) {
        alertCount.textContent = String(activeAlarmCount);
        alertCount.hidden = activeAlarmCount === 0;
    }

    if (notificationDot) {
        notificationDot.hidden = activeAlarmCount === 0;
    }
}


function setupRefreshButton() {
    const refreshButton =
        document.querySelector("#refreshButton");

    if (!refreshButton) {
        return;
    }

    refreshButton.addEventListener("click", async () => {
        await refreshDashboard(refreshButton);
    });
}


async function refreshDashboard(button) {
    if (!button) {
        console.warn("Refresh button not found.");
        return;
    }

    const originalText = button.textContent;

    button.disabled = true;
    button.textContent = "Refreshing...";

    try {
        const allResourcesLoaded =
            await loadDashboardResources();

        await loadDashboardAlerts();

        updateLastUpdatedTime();

        if (allResourcesLoaded) {
            showNotification(
                "Dashboard resources refreshed successfully.",
                "success"
            );
        } else {
            showNotification(
                "Some resources could not be retrieved.",
                "warning"
            );
        }

    } catch (error) {
        console.error(
            "Dashboard refresh failed:",
            error
        );

        showNotification(
            "Unable to refresh dashboard. Please try again.",
            "warning"
        );

    } finally {
        button.disabled = false;
        button.textContent = originalText;
    }
}


/* =========================================
   Fetch Resource Data
   ========================================= */

async function fetchResources(endpoint) {
    const response = await fetch(
        `${API_BASE_URL}${endpoint}`
    );

    if (!response.ok) {
        throw new Error(
            `API returned HTTP ${response.status}`
        );
    }

    const data = await response.json();

    if (!Array.isArray(data.resources)) {
        throw new Error(
            "Invalid resource response received from API."
        );
    }

    return data.resources;
}


/* =========================================
   Load All Dashboard Resources
   ========================================= */

async function loadDashboardResources() {
    const results = await Promise.allSettled([
        loadEC2Resources(),
        loadS3Resources(),
        loadRDSResources()
    ]);

    results.forEach((result, index) => {
        if (result.status === "rejected") {
            const resourceNames = ["EC2", "S3", "RDS"];

            console.error(
                `${resourceNames[index]} unexpected loading error:`,
                result.reason
            );
        }
    });

    updateLastUpdatedTime();

    return results.every(
        result =>
            result.status === "fulfilled" &&
            result.value === true
    );
}


/* =========================================
   CloudWatch Dashboard Alerts
   ========================================= */

async function loadDashboardAlerts() {
    const alertsList =
        document.querySelector("#alertsList");

    if (!alertsList) {
        console.warn("Dashboard alerts container not found.");
        return;
    }

    try {
        const response = await fetch(
            `${API_BASE_URL}/api/v1/monitoring`
        );

        if (!response.ok) {
            throw new Error(
                `Monitoring API returned HTTP ${response.status}`
            );
        }

        const data = await response.json();

        if (
            !data ||
            data.status === "error" ||
            !Array.isArray(data.cloudwatch_alarms)
        ) {
            throw new Error(
                "Invalid CloudWatch alarm response."
            );
        }

        latestCloudWatchAlarms = data.cloudwatch_alarms;

        updateAlertIndicators(latestCloudWatchAlarms);

        renderDashboardAlerts(
            latestCloudWatchAlarms,
            alertsList
        );

    } catch (error) {
        console.error(
            "Unable to load CloudWatch alarms:",
            error
        );

        latestCloudWatchAlarms = null;

        updateAlertIndicators(null);

        renderDashboardAlertMessage(
            alertsList,
            "CloudWatch alarms are currently unavailable."
        );
    }
}


function renderDashboardAlerts(alarms, container) {
    container.replaceChildren();

    if (alarms.length === 0) {
        renderDashboardAlertMessage(
            container,
            "No CloudWatch alarms were returned for this AWS account and region."
        );

        return;
    }

    alarms.forEach(alarm => {
        const safeAlarm =
            alarm && typeof alarm === "object" ? alarm : {};

        const state = String(
            safeAlarm.state || "UNKNOWN"
        ).toUpperCase();

        let indicatorClass = "info-indicator";

        if (state === "ALARM") {
            indicatorClass = "critical";
        } else if (state === "INSUFFICIENT_DATA") {
            indicatorClass = "warning-indicator";
        }

        const row = document.createElement("div");
        row.className = "alert-row";

        const indicator = document.createElement("div");
        indicator.className =
            `alert-indicator ${indicatorClass}`;

        indicator.setAttribute("aria-hidden", "true");

        const content = document.createElement("div");
        content.className = "alert-content";

        const title = document.createElement("strong");
        title.textContent =
            safeAlarm.name || "Unnamed CloudWatch alarm";

        const description = document.createElement("span");

        const details = [
            safeAlarm.description,
            [
                safeAlarm.metric_name,
                safeAlarm.namespace
            ].filter(Boolean).join(" · "),
            safeAlarm.state_reason
        ].filter(Boolean);

        description.textContent =
            details.join(" · ") ||
            `CloudWatch alarm state: ${state}`;

        const status = document.createElement("span");
        status.className = "alert-time";
        status.textContent = state;

        content.append(title, description);

        row.append(
            indicator,
            content,
            status
        );

        container.appendChild(row);
    });
}


function renderDashboardAlertMessage(container, message) {
    container.replaceChildren();

    const emptyState = document.createElement("div");
    emptyState.className = "empty-state";

    const paragraph = document.createElement("p");
    paragraph.textContent = message;

    emptyState.appendChild(paragraph);
    container.appendChild(emptyState);
}


/* =========================================
   EC2 Resource Integration
   ========================================= */

async function loadEC2Resources() {
    try {
        const instances = await fetchResources(
            "/api/v1/resources/ec2"
        );

        const totalInstances = instances.length;

        const runningInstances = instances.filter(
            instance =>
                String(instance.state).toLowerCase() === "running"
        ).length;

        const stoppedInstances = instances.filter(
            instance =>
                String(instance.state).toLowerCase() === "stopped"
        ).length;

        setElementText(
            "ec2Count",
            totalInstances.toLocaleString()
        );

        setElementText(
            "ec2Running",
            `Running: ${runningInstances}`
        );

        setElementText(
            "ec2Stopped",
            `Stopped: ${stoppedInstances}`
        );

        setResourceBadge(
            "ec2Health",
            "Connected",
            true
        );

        setElementText(
            "ec2SystemCount",
            `${totalInstances} instances`
        );

        setSystemStatus(
            "ec2SystemStatus",
            "Connected",
            true
        );

        return true;

    } catch (error) {
        console.error(
            "EC2 resource loading failed:",
            error
        );

        setEC2Unavailable();

        return false;
    }
}


function setEC2Unavailable() {
    setElementText("ec2Count", "—");
    setElementText("ec2Running", "Running: —");
    setElementText("ec2Stopped", "Stopped: —");

    setResourceBadge(
        "ec2Health",
        "Unavailable",
        false
    );

    setElementText(
        "ec2SystemCount",
        "Unavailable"
    );

    setSystemStatus(
        "ec2SystemStatus",
        "Unavailable",
        false
    );
}


/* =========================================
   S3 Resource Integration
   ========================================= */

async function loadS3Resources() {
    try {
        const buckets = await fetchResources(
            "/api/v1/resources/s3"
        );

        const totalBuckets = buckets.length;

        setElementText(
            "s3Count",
            totalBuckets.toLocaleString()
        );

        setElementText(
            "s3Inventory",
            `${totalBuckets} buckets listed`
        );

        setElementText(
            "s3Status",
            "Inventory loaded"
        );

        setResourceBadge(
            "s3Health",
            "Connected",
            true
        );

        setElementText(
            "s3SystemCount",
            `${totalBuckets} buckets`
        );

        setSystemStatus(
            "s3SystemStatus",
            "Connected",
            true
        );

        return true;

    } catch (error) {
        console.error(
            "S3 resource loading failed:",
            error
        );

        setS3Unavailable();

        return false;
    }
}


function setS3Unavailable() {
    setElementText("s3Count", "—");

    setElementText(
        "s3Inventory",
        "Inventory unavailable"
    );

    setElementText(
        "s3Status",
        "API unavailable"
    );

    setResourceBadge(
        "s3Health",
        "Unavailable",
        false
    );

    setElementText(
        "s3SystemCount",
        "Unavailable"
    );

    setSystemStatus(
        "s3SystemStatus",
        "Unavailable",
        false
    );
}


/* =========================================
   RDS Resource Integration
   ========================================= */

async function loadRDSResources() {
    try {
        const databases = await fetchResources(
            "/api/v1/resources/rds"
        );

        const totalDatabases = databases.length;

        const availableDatabases = databases.filter(
            database =>
                String(database.status).toLowerCase() === "available"
        ).length;

        const otherDatabases =
            totalDatabases - availableDatabases;

        setElementText(
            "rdsCount",
            totalDatabases.toLocaleString()
        );

        setElementText(
            "rdsAvailable",
            `Available: ${availableDatabases}`
        );

        setElementText(
            "rdsOther",
            `Other states: ${otherDatabases}`
        );

        setResourceBadge(
            "rdsHealth",
            "Connected",
            true
        );

        setElementText(
            "rdsSystemCount",
            `${totalDatabases} databases`
        );

        setSystemStatus(
            "rdsSystemStatus",
            "Connected",
            true
        );

        return true;

    } catch (error) {
        console.error(
            "RDS resource loading failed:",
            error
        );

        setRDSUnavailable();

        return false;
    }
}


function setRDSUnavailable() {
    setElementText("rdsCount", "—");

    setElementText(
        "rdsAvailable",
        "Available: —"
    );

    setElementText(
        "rdsOther",
        "Other states: —"
    );

    setResourceBadge(
        "rdsHealth",
        "Unavailable",
        false
    );

    setElementText(
        "rdsSystemCount",
        "Unavailable"
    );

    setSystemStatus(
        "rdsSystemStatus",
        "Unavailable",
        false
    );
}


/* =========================================
   Safe DOM Update Helper
   ========================================= */

function setElementText(elementId, value) {
    const element = document.getElementById(elementId);

    if (!element) {
        console.warn(
            `Element not found: ${elementId}`
        );

        return;
    }

    element.textContent = value;
}


/* =========================================
   Resource and System Status Helpers
   ========================================= */

function setResourceBadge(elementId, message, connected) {
    const element = document.getElementById(elementId);

    if (!element) {
        console.warn(
            `Element not found: ${elementId}`
        );

        return;
    }

    element.textContent = message;

    element.classList.remove("healthy", "warning");

    element.classList.add(
        connected ? "healthy" : "warning"
    );
}


function setSystemStatus(elementId, message, connected) {
    const element = document.getElementById(elementId);

    if (!element) {
        console.warn(
            `Element not found: ${elementId}`
        );

        return;
    }

    element.textContent = message;

    element.classList.remove(
        "operational",
        "warning-status"
    );

    element.classList.add(
        connected ? "operational" : "warning-status"
    );
}


/* =========================================
   Last Updated Time
   ========================================= */

function updateLastUpdatedTime() {
    const elements = document.querySelectorAll(
        ".last-updated"
    );

    if (elements.length === 0) {
        return;
    }

    const now = new Date();

    const formattedTime = now.toLocaleTimeString(
        [],
        {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit"
        }
    );

    elements.forEach(element => {
        element.textContent =
            `Last updated: ${formattedTime}`;
    });
}


/* =========================================
   Notifications
   ========================================= */

function setupNotificationButton() {
    const notificationButton =
        document.querySelector(".icon-button");

    if (!notificationButton) {
        return;
    }

    notificationButton.addEventListener("click", () => {
        if (!Array.isArray(latestCloudWatchAlarms)) {
            showNotification(
                "CloudWatch alarm data is currently unavailable.",
                "warning"
            );

            return;
        }

        const activeAlarmCount =
            latestCloudWatchAlarms.filter(alarm =>
                String(alarm?.state || "").toUpperCase() === "ALARM"
            ).length;

        if (activeAlarmCount === 0) {
            showNotification(
                "No active CloudWatch alarms.",
                "success"
            );

            return;
        }

        showNotification(
            `${activeAlarmCount} active CloudWatch alarm(s) require attention.`,
            "warning"
        );
    });
}


function showNotification(message, type = "info") {
    const existingNotification =
        document.querySelector(".toast-notification");

    if (existingNotification) {
        existingNotification.remove();
    }

    const notification =
        document.createElement("div");

    notification.className =
        `toast-notification toast-${type}`;

    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.classList.add("show");
    }, 10);

    setTimeout(() => {
        notification.classList.remove("show");

        setTimeout(() => {
            notification.remove();
        }, 300);

    }, 3000);
}


/* =========================================
   Sidebar Navigation
   ========================================= */

function setupNavigation() {
    const navigationLinks =
        document.querySelectorAll(
            ".navigation .nav-item"
        );

    navigationLinks.forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();

            const targetSelector =
                link.dataset.target;

            const labelElement =
                Array.from(link.querySelectorAll("span"))
                    .find(span =>
                        !span.classList.contains("nav-icon") &&
                        !span.classList.contains("alert-count")
                    );

            const pageName =
                labelElement?.textContent.trim() ||
                "Section";

            if (!targetSelector) {
                showNotification(
                    `${pageName} section is not available yet.`,
                    "info"
                );

                return;
            }

            const target =
                document.querySelector(targetSelector);

            if (!target) {
                showNotification(
                    `${pageName} section could not be found.`,
                    "warning"
                );

                return;
            }

            navigationLinks.forEach(item => {
                item.classList.remove("active");
            });

            link.classList.add("active");

            target.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        });
    });
}


/* =========================================
   View All Alerts Navigation
   ========================================= */

function setupViewAllLink() {
    const viewAllLink =
        document.querySelector(".alerts-panel .view-all");

    const alertsPanel =
        document.querySelector("#alertsPanel");

    if (!viewAllLink || !alertsPanel) {
        return;
    }

    viewAllLink.addEventListener("click", event => {
        event.preventDefault();

        alertsPanel.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });
}


/* =========================================
   Backend API Health Check
   ========================================= */

async function checkBackendHealth() {
    try {
        const response = await fetch(
            `${API_BASE_URL}/health`
        );

        if (!response.ok) {
            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }

        const data = await response.json();

        console.log(
            "Backend health:",
            data.status
        );

    } catch (error) {
        console.error(
            "Backend health check failed:",
            error
        );
    }
}
