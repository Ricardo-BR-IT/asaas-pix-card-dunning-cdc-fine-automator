import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

def test_evaluate_cdc_late_fees_standard():
    payload = {
        "invoice_id": "pay_98374928374",
        "original_value": 1500.0,
        "days_overdue": 14,
        "apply_cdc_fine": True,
        "interest_rate_monthly": 1.0
    }
    result = execute_action("evaluate_cdc_late_fees", payload, {})
    
    assert result["invoice_id"] == "pay_98374928374"
    assert result["cdc_fine_applied"] == 30.00
    assert result["total_due"] > 1530.00
    assert result["status"] == "evaluated"
    assert "Art. 42" in result["legal_basis"]

def test_generate_recovery_pix_brcode_edge_cases():
    payload = {
        "invoice_id": "inv_123",
        "original_value": 100.0,
        "days_overdue": 30,
        "pix_key": "test@key.com",
        "merchant_name": "A" * 30,
        "merchant_city": "B" * 20
    }
    result = execute_action("generate_recovery_pix_brcode", payload, {})
    
    assert result["status"] == "pix_generated_successfully"
    assert len(result["txid"]) == 25
    assert result["pix_copia_e_cola"].startswith("000201")
    assert result["recovery_amount"] > 100.0
    assert len(result["checksum_crc16"]) == 4

def test_handle_webhook_payment_failed():
    payload = {
        "invoice_id": "pay_fail_001",
        "original_value": 50.0,
        "days_overdue": 0
    }
    tenant_ctx = {"tenant_id": "tenant_abc", "access_token": "secret"}
    
    response = handle_webhook("INVOICE.PAYMENT_FAILED", payload, tenant_ctx)
    
    assert response["handled"] is True
    assert response["dunning_action"] == "instant_pix_recovery_dispatched"
    assert response["execution_result"]["invoice_id"] == "pay_fail_001"
    assert "pix_copia_e_cola" in response["execution_result"]

def test_resilience_invalid_inputs():
    # Test unsupported action fallback
    result = execute_action("unknown_action", {"original_value": 10}, {})
    assert result["status"] == "unsupported_action_default"
    
    # Test zero values
    zero_payload = {"original_value": 0, "days_overdue": 0}
    res = execute_action("evaluate_cdc_late_fees", zero_payload, {})
    assert res["total_due"] == 0.0
    
    # Test invalid types
    with pytest.raises(ValueError):
        execute_action("evaluate_cdc_late_fees", "not_a_dict", {})

def test_sync_asaas_billing_status():
    payload = {"invoice_id": "sync_1"}
    ctx = {"access_token": "valid_token", "tenant_id": "t1"}
    
    result = execute_action("sync_asaas_billing_status", payload, ctx)
    
    assert result["sync_mode"] == "live_asaas_api_ready"
    assert result["remote_status"] == "SYNCHRONIZED"
    assert result["tenant_id"] == "t1"
    assert result["synced_at"].endswith("Z")

def test_webhook_overdue_logic():
    payload = {"invoice_id": "overdue_1", "original_value": 200.0, "days_overdue": 5}
    response = handle_webhook("PAYMENT_OVERDUE", payload, {})
    
    assert response["dunning_action"] == "cdc_late_fees_applied"
    assert response["execution_result"]["days_overdue"] == 5
    assert response["execution_result"]["cdc_fine_applied"] == 4.00