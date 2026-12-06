# Asaas Pix Card Dunning & CDC Fine Automator (ASAAS)

Automatiza a régua de cobrança aplicando multa de 2% e juros pro-rata de 1% a.m. conforme o Art. 42 do CDC, gerando instantaneamente um Pix Copia-e-Cola com CRC16-CCITT em caso de falha no cartão.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/asaas/asaas-pix-card-dunning-cdc-fine-automator
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/asaas/asaas-pix-card-dunning-cdc-fine-automator/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/asaas/asaas-pix-card-dunning-cdc-fine-automator`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/asaas-pix-card-dunning-cdc-fine-automator/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
