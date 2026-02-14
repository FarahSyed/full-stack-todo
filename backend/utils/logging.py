import logging
import sys
from datetime import datetime
from typing import Dict, Any
import json
from fastapi import Request
import traceback


class SecurityLogger:
    """
    Comprehensive logging system with security event tracking
    """

    def __init__(self):
        self.logger = logging.getLogger("security_logger")
        self.logger.setLevel(logging.INFO)

        # Prevent adding multiple handlers if already configured
        if not self.logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """
        Log security-related events
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "details": details,
            "category": "security"
        }

        self.logger.info(json.dumps(log_entry))

    def log_user_action(self, user_id: str, action: str, ip_address: str, additional_info: Dict[str, Any] = None):
        """
        Log user actions for audit trail
        """
        details = {
            "user_id": user_id,
            "action": action,
            "ip_address": ip_address
        }

        if additional_info:
            details.update(additional_info)

        self.log_security_event("user_action", details)

    def log_authentication_attempt(self, email: str, success: bool, ip_address: str, reason: str = None):
        """
        Log authentication attempts (successful and failed)
        """
        details = {
            "email": email,
            "success": success,
            "ip_address": ip_address
        }

        if reason:
            details["reason"] = reason

        self.log_security_event("auth_attempt", details)

    def log_unauthorized_access(self, user_id: str, resource: str, ip_address: str, method: str = None):
        """
        Log unauthorized access attempts
        """
        details = {
            "user_id": user_id,
            "resource": resource,
            "ip_address": ip_address
        }

        if method:
            details["method"] = method

        self.log_security_event("unauthorized_access", details)

    def log_rate_limit_violation(self, ip_address: str, limit: str, endpoint: str):
        """
        Log rate limit violations
        """
        details = {
            "ip_address": ip_address,
            "limit": limit,
            "endpoint": endpoint
        }

        self.log_security_event("rate_limit_violation", details)

    def log_data_modification(self, user_id: str, action: str, resource_type: str, resource_id: str, ip_address: str):
        """
        Log data modification events for audit trail
        """
        details = {
            "user_id": user_id,
            "action": action,  # CREATE, UPDATE, DELETE
            "resource_type": resource_type,
            "resource_id": resource_id,
            "ip_address": ip_address
        }

        self.log_security_event("data_modification", details)


# Global security logger instance
security_logger = SecurityLogger()


def setup_logging():
    """
    Setup comprehensive logging for the application
    """
    # Setup general application logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('app.log')
        ]
    )

    # Additional loggers can be configured here
    logger = logging.getLogger(__name__)
    logger.info("Logging system initialized")

    return security_logger


def log_request_middleware(request: Request, response_time: float = None):
    """
    Middleware function to log incoming requests
    """
    # This would be used in a middleware implementation
    pass