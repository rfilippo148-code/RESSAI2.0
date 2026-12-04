import 'package:flutter/material.dart';
import '../app_controller.dart';
import '../widgets/glass_card.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key, required this.controller});
  final RessaiController controller;

  String _money(dynamic value) {
    final amount = double.tryParse(value?.toString() ?? '');
    return amount == null ? '—' : '${amount.toStringAsFixed(2)} €';
  }

  @override
  Widget build(BuildContext context) {
    final available = controller.capital['available_eur'];
    final initial = controller.capital['initial_capital_eur'];
    return Scaffold(
      body: Stack(
        children: [
          const Positioned.fill(child: RessaiBackdrop()),
          SafeArea(
            child: RefreshIndicator(
              onRefresh: controller.refreshDashboard,
              child: ListView(
                padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
                children: [
                  Row(
                    children: [
                      const Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('RESSAI', style: TextStyle(
                              letterSpacing: 3, fontWeight: FontWeight.w800,
                              color: Color(0xFF64748B))),
                            SizedBox(height: 5),
                            Text('Panoramica', style: TextStyle(
                              fontSize: 31, fontWeight: FontWeight.w700, letterSpacing: -1)),
                          ],
                        ),
                      ),
                      IconButton(
                        tooltip: 'Aggiorna',
                        onPressed: controller.isRefreshing ? null : controller.refreshDashboard,
                        icon: const Icon(Icons.refresh_rounded),
                      ),
                      IconButton(
                        tooltip: 'Esci',
                        onPressed: controller.signOut,
                        icon: const Icon(Icons.logout_rounded),
                      ),
                    ],
                  ),
                  const SizedBox(height: 20),
                  const GlassCard(
                    child: Row(
                      children: [
                        Icon(Icons.shield_outlined, color: Color(0xFF3B806D), size: 28),
                        SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text('Ambiente protetto', style: TextStyle(fontWeight: FontWeight.w700)),
                              SizedBox(height: 4),
                              Text('Modalità simulazione · nessun ordine o pagamento reale',
                                style: TextStyle(fontSize: 12, color: Color(0xFF64748B))),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (controller.error != null) ...[
                    const SizedBox(height: 12),
                    GlassCard(child: Text(controller.error!,
                      style: const TextStyle(color: Color(0xFFB54747)))),
                  ],
                  const SizedBox(height: 22),
                  const Text('Controllo finanziario',
                    style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 12,
                    runSpacing: 12,
                    children: [
                      for (final budget in controller.budgets)
                        SizedBox(
                          width: 158,
                          child: GlassCard(
                            child: _Metric(
                              label: budget['category'] == 'ai_monthly'
                                  ? 'Budget AI · mese' : 'Infrastruttura · mese',
                              value: _money(budget['remaining_eur']),
                              detail: 'Residuo su ${_money(budget['limit_eur'])}',
                            ),
                          ),
                        ),
                      SizedBox(
                        width: 158,
                        child: GlassCard(
                          child: _Metric(
                            label: 'Capitale commerciale libero',
                            value: _money(available),
                            detail: 'Iniziale ${_money(initial)}',
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  const Text('Acquisti da approvare',
                    style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
                  const SizedBox(height: 10),
                  if (controller.purchaseRequests.where((item) =>
                      item is Map && item['status'] == 'pending').isEmpty)
                    const GlassCard(
                      child: Row(children: [
                        Icon(Icons.check_circle_outline, color: Color(0xFF3B806D)),
                        SizedBox(width: 10),
                        Expanded(child: Text('Non ci sono richieste in attesa.')),
                      ]),
                    )
                  else
                    for (final request in controller.purchaseRequests.where((item) =>
                        item is Map && item['status'] == 'pending'))
                      _PurchaseCard(
                        request: request as Map,
                        onApprove: () => _confirmPurchase(
                          context,
                          request as Map,
                          true,
                          () => controller.approvePurchase((request as Map)['id'].toString()),
                        ),
                        onReject: () => _confirmPurchase(
                          context,
                          request as Map,
                          false,
                          () => controller.rejectPurchase((request as Map)['id'].toString()),
                        ),
                      ),
                  const SizedBox(height: 24),
                  Row(
                    children: [
                      const Expanded(child: Text('I tuoi bot',
                        style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700))),
                      Text('${controller.bots.length}/10',
                        style: const TextStyle(color: Color(0xFF64748B))),
                    ],
                  ),
                  const SizedBox(height: 10),
                  GlassCard(
                    padding: EdgeInsets.zero,
                    child: Column(
                      children: [
                        for (var index = 0; index < controller.bots.length; index++) ...[
                          _BotRow(bot: controller.bots[index]),
                          if (index < controller.bots.length - 1)
                            const Divider(height: 1, indent: 58),
                        ],
                      ],
                    ),
                  ),
                  if (controller.bots.isEmpty) ...[
                    const SizedBox(height: 12),
                    const Text('Nessun bot ricevuto dal server.',
                      style: TextStyle(color: Color(0xFF64748B))),
                  ],
                  const SizedBox(height: 20),
                  const Text(
                    'I bot sono predisposti ma non ancora autorizzati a svolgere operazioni aziendali reali.',
                    style: TextStyle(fontSize: 12, color: Color(0xFF64748B), height: 1.5),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Metric extends StatelessWidget {
  const _Metric({required this.label, required this.value, required this.detail});
  final String label;
  final String value;
  final String detail;
  @override
  Widget build(BuildContext context) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
          const SizedBox(height: 9),
          Text(value, style: const TextStyle(fontSize: 23, fontWeight: FontWeight.w800)),
          const SizedBox(height: 5),
          Text(detail, style: const TextStyle(fontSize: 10, color: Color(0xFF8793A4))),
        ],
      );
}

class _BotRow extends StatelessWidget {
  const _BotRow({required this.bot});
  final dynamic bot;
  @override
  Widget build(BuildContext context) {
    final enabled = bot is Map && bot['enabled'] == true;
    final name = bot is Map ? (bot['name']?.toString() ?? 'Bot') : 'Bot';
    final status = bot is Map ? (bot['status']?.toString() ?? 'inactive') : 'inactive';
    return ListTile(
      leading: const Icon(Icons.smart_toy_outlined, color: Color(0xFF526B91)),
      title: Text(name, style: const TextStyle(fontWeight: FontWeight.w600)),
      subtitle: Text(status, style: const TextStyle(fontSize: 11)),
      trailing: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
        decoration: BoxDecoration(
          color: enabled ? const Color(0xFFE5F3EC) : const Color(0xFFEEF1F5),
          borderRadius: BorderRadius.circular(20),
        ),
        child: Text(enabled ? 'Attivo' : 'Inattivo',
          style: TextStyle(fontSize: 11,
            color: enabled ? const Color(0xFF35745B) : const Color(0xFF64748B))),
      ),
    );
  }
}


Future<void> _confirmPurchase(
  BuildContext context,
  Map request,
  bool approve,
  Future<void> Function() onConfirmed,
) async {
  final amount = request['amount_eur']?.toString() ?? '—';
  final vendor = request['vendor']?.toString() ?? 'Venditore';
  final product = request['product_reference']?.toString() ?? 'Prodotto';
  final confirmed = await showDialog<bool>(
    context: context,
    builder: (dialogContext) => AlertDialog(
      title: Text(approve ? 'Confermi l’approvazione?' : 'Rifiuti la richiesta?'),
      content: Text(
        approve
            ? 'Stai autorizzando la richiesta per $product da $vendor, per $amount €. Il capitale verrà riservato. Nessun ordine o pagamento sarà eseguito.'
            : 'La richiesta per $product da $vendor verrà rifiutata. Non verrà effettuato alcun ordine o pagamento.',
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(dialogContext, false),
          child: const Text('Annulla'),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(dialogContext, true),
          child: Text(approve ? 'Conferma approvazione' : 'Conferma rifiuto'),
        ),
      ],
    ),
  );
  if (confirmed == true && context.mounted) {
    await onConfirmed();
  }
}

class _PurchaseCard extends StatelessWidget {
  const _PurchaseCard({
    required this.request,
    required this.onApprove,
    required this.onReject,
  });
  final Map request;
  final VoidCallback onApprove;
  final VoidCallback onReject;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: 10),
        child: GlassCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(request['product_reference']?.toString() ?? 'Prodotto',
                  style: const TextStyle(fontWeight: FontWeight.w700)),
              const SizedBox(height: 5),
              Text(request['vendor']?.toString() ?? 'Venditore non indicato',
                  style: const TextStyle(color: Color(0xFF64748B), fontSize: 12)),
              const SizedBox(height: 5),
              Text('Quantità: ${request['quantity']?.toString() ?? '—'}',
                  style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
              const SizedBox(height: 8),
              Text('${request['amount_eur']?.toString() ?? '—'} €',
                  style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
              const SizedBox(height: 12),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  FilledButton.tonal(onPressed: onReject, child: const Text('Rifiuta')),
                  FilledButton(onPressed: onApprove, child: const Text('Approva')),
                ],
              ),
            ],
          ),
        ),
      );
}
