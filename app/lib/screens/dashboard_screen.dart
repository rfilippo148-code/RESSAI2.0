import 'package:flutter/material.dart';
import '../app_controller.dart';
import '../widgets/glass_card.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key, required this.controller});
  final RessaiController controller;
  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  int _selectedIndex = 0;
  bool _showBotsOnHome = true;
  bool _showPurchasesOnHome = true;
  RessaiController get controller => widget.controller;

  String _money(dynamic value) {
    final amount = double.tryParse(value?.toString() ?? '');
    return amount == null ? '—' : '${amount.toStringAsFixed(2)} €';
  }

  String get _pageTitle => const ['Panoramica', 'I tuoi bot', 'Contabilità', 'Acquisti', 'Operazioni'][_selectedIndex];

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: const Color(0xFFF1F4F9),
        appBar: AppBar(
          backgroundColor: const Color(0xFFF1F4F9).withValues(alpha: .88),
          elevation: 0,
          titleSpacing: 20,
          title: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('RESSAI', style: TextStyle(fontSize: 11, letterSpacing: 3,
                fontWeight: FontWeight.w800, color: Color(0xFF64748B))),
              Text(_pageTitle, style: const TextStyle(fontSize: 21,
                fontWeight: FontWeight.w700, color: Color(0xFF1F2937))),
            ],
          ),
          actions: [
            IconButton(tooltip: 'Personalizza dashboard', onPressed: _openCustomization,
              icon: const Icon(Icons.tune_rounded)),
            IconButton(tooltip: 'Aggiorna',
              onPressed: controller.isRefreshing ? null : controller.refreshDashboard,
              icon: const Icon(Icons.refresh_rounded)),
            IconButton(tooltip: 'Esci', onPressed: controller.signOut,
              icon: const Icon(Icons.logout_rounded)),
            const SizedBox(width: 8),
          ],
        ),
        body: Stack(
          children: [
            const Positioned.fill(child: RessaiBackdrop()),
            SafeArea(
              top: false,
              child: IndexedStack(
                index: _selectedIndex,
                children: [_homePage(), _botsPage(), _financePage(), _purchasesPage(), _operationsPage()],
              ),
            ),
          ],
        ),
        bottomNavigationBar: NavigationBar(
          selectedIndex: _selectedIndex,
          onDestinationSelected: (index) => setState(() => _selectedIndex = index),
          destinations: const [
            NavigationDestination(icon: Icon(Icons.space_dashboard_outlined), selectedIcon: Icon(Icons.space_dashboard), label: 'Home'),
            NavigationDestination(icon: Icon(Icons.smart_toy_outlined), selectedIcon: Icon(Icons.smart_toy), label: 'Bot'),
            NavigationDestination(icon: Icon(Icons.account_balance_wallet_outlined), selectedIcon: Icon(Icons.account_balance_wallet), label: 'Finanza'),
            NavigationDestination(icon: Icon(Icons.shopping_bag_outlined), selectedIcon: Icon(Icons.shopping_bag), label: 'Acquisti'),
            NavigationDestination(icon: Icon(Icons.inventory_2_outlined), selectedIcon: Icon(Icons.inventory_2), label: 'Attività'),
          ],
        ),
      );

  Widget _homePage() {
    final pending = controller.purchaseRequests.where(
      (item) => item is Map && item['status'] == 'pending',
    ).toList();
    return RefreshIndicator(
      onRefresh: controller.refreshDashboard,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 30),
        children: [
          const GlassCard(
            child: Row(children: [
              Icon(Icons.shield_outlined, color: Color(0xFF3B806D), size: 28),
              SizedBox(width: 12),
              Expanded(child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Ambiente protetto', style: TextStyle(fontWeight: FontWeight.w700)),
                  SizedBox(height: 4),
                  Text('Modalità simulazione · nessun ordine o pagamento reale',
                    style: TextStyle(fontSize: 12, color: Color(0xFF64748B))),
                ],
              )),
            ]),
          ),
          if (controller.error != null) ...[
            const SizedBox(height: 12),
            GlassCard(child: Text(controller.error!, style: const TextStyle(color: Color(0xFFB54747)))),
          ],
          const SizedBox(height: 20),
          const Text('Situazione finanziaria', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
          const SizedBox(height: 10),
          _capitalCard(),
          const SizedBox(height: 14),
          _budgetCards(),
          if (_showPurchasesOnHome) ...[
            const SizedBox(height: 22),
            Row(children: [
              const Expanded(child: Text('Acquisti da approvare',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700))),
              Text('${pending.length} in attesa',
                style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
              TextButton(onPressed: () => setState(() => _selectedIndex = 3), child: const Text('Apri')),
            ]),
            if (pending.isEmpty)
              const GlassCard(child: Row(children: [
                Icon(Icons.check_circle_outline, color: Color(0xFF3B806D)),
                SizedBox(width: 10),
                Expanded(child: Text('Non ci sono richieste in attesa.')),
              ]))
            else
              for (final item in pending.take(3))
                _PurchaseCard(
                  request: item as Map,
                  onApprove: () => _confirmPurchase(item as Map, true),
                  onReject: () => _confirmPurchase(item as Map, false),
                ),
          ],
          if (_showBotsOnHome) ...[
            const SizedBox(height: 22),
            Row(children: [
              const Expanded(child: Text('Stato dei bot',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700))),
              Text('${controller.bots.length}/10',
                style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
              TextButton(onPressed: () => setState(() => _selectedIndex = 1), child: const Text('Apri')),
            ]),
            GlassCard(
              padding: EdgeInsets.zero,
              child: Column(children: [
                for (var index = 0; index < controller.bots.length && index < 5; index++)
                  _BotRow(bot: controller.bots[index]),
              ]),
            ),
          ],
          const SizedBox(height: 18),
          const Text('Le operazioni reali restano disabilitate. Gli acquisti richiedono sempre la tua approvazione.',
            style: TextStyle(fontSize: 12, color: Color(0xFF64748B), height: 1.5)),
        ],
      ),
    );
  }

  Widget _botsPage() => RefreshIndicator(
        onRefresh: controller.refreshDashboard,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 30),
          children: [
            Text('${controller.bots.length} bot configurati su 10',
              style: const TextStyle(color: Color(0xFF64748B))),
            const SizedBox(height: 12),
            for (final bot in controller.bots)
              Padding(padding: const EdgeInsets.only(bottom: 10),
                child: GlassCard(child: _BotRow(
                  bot: bot,
                  showDescription: true,
                  onToggle: (enabled) => controller.setBotEnabled(
                    bot['code'].toString(), enabled,
                  ),
                ))),
            if (controller.bots.isEmpty)
              const GlassCard(child: Text('Nessuna configurazione bot ricevuta dal server.')),
          ],
        ),
      );

  Widget _financePage() => RefreshIndicator(
        onRefresh: controller.refreshDashboard,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 30),
          children: [
            _capitalCard(),
            const SizedBox(height: 18),
            const Text('Budget mensili', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
            const SizedBox(height: 10),
            for (final budget in controller.budgets)
              Padding(padding: const EdgeInsets.only(bottom: 10),
                child: _BudgetCard(budget: budget, money: _money)),
            const SizedBox(height: 12),
            const GlassCard(child: Text(
              'Il capitale libero è calcolato dopo movimenti aziendali verificati, riserve, spese previste e acquisti approvati. I movimenti personali e non verificati restano esclusi.',
              style: TextStyle(fontSize: 12, height: 1.5, color: Color(0xFF64748B)))),
          ],
        ),
      );

  Widget _purchasesPage() => RefreshIndicator(
        onRefresh: controller.refreshDashboard,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 30),
          children: [
            const Text('Ogni acquisto richiede una decisione esplicita.',
              style: TextStyle(color: Color(0xFF64748B))),
            const SizedBox(height: 12),
            for (final item in controller.purchaseRequests)
              Padding(padding: const EdgeInsets.only(bottom: 10),
                child: _PurchaseCard(
                  request: item as Map,
                  onApprove: item['status'] == 'pending'
                      ? () => _confirmPurchase(item as Map, true) : null,
                  onReject: item['status'] == 'pending'
                      ? () => _confirmPurchase(item as Map, false) : null,
                )),
            if (controller.purchaseRequests.isEmpty)
              const GlassCard(child: Text('Nessuna richiesta d’acquisto registrata.')),
          ],
        ),
      );

  Widget _operationsPage() => RefreshIndicator(
        onRefresh: controller.refreshDashboard,
        child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 30),
        children: [
          const Text('Avvisi del sistema', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
          const SizedBox(height: 10),
          if (controller.systemAlerts.isEmpty)
            const GlassCard(child: Text('Nessun avviso registrato.')),
          for (final alert in controller.systemAlerts)
            _SystemAlertCard(
              alert: alert as Map,
              onAcknowledge: alert['status'] == 'firing'
                  ? () => controller.acknowledgeAlert(alert['id'].toString()) : null,
            ),
          GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Icon(Icons.storefront_outlined, size: 28, color: Color(0xFF526B91)),
            SizedBox(height: 10),
            Text('Vendite', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            SizedBox(height: 6),
            Text('I collegamenti ai marketplace, gli annunci, gli ordini e i dati di vendita non sono ancora attivi. Non vengono mostrati dati simulati.',
              style: TextStyle(fontSize: 12, height: 1.5, color: Color(0xFF64748B))),
          ])),
          SizedBox(height: 12),
          GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Icon(Icons.inventory_2_outlined, size: 28, color: Color(0xFF526B91)),
            SizedBox(height: 10),
            Text('Magazzino', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            SizedBox(height: 6),
            Text('Inventario, ricezione prodotti e sincronizzazione disponibilità saranno attivati dopo l’integrazione dei flussi di vendita e acquisto.',
              style: TextStyle(fontSize: 12, height: 1.5, color: Color(0xFF64748B))),
          ])),
        ],
      ));

  Widget _capitalCard() {
    final capital = controller.capital;
    return GlassCard(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Text('Capitale commerciale libero', style: TextStyle(fontSize: 13, color: Color(0xFF64748B))),
        const SizedBox(height: 8),
        Text(_money(capital['available_eur']),
          style: const TextStyle(fontSize: 30, fontWeight: FontWeight.w800, letterSpacing: -1)),
        const SizedBox(height: 12),
        Wrap(spacing: 18, runSpacing: 10, children: [
          _SmallMetric(label: 'Capitale iniziale', value: _money(capital['initial_capital_eur'])),
          _SmallMetric(label: 'Liquidità verificata', value: _money(capital['verified_liquid_eur'])),
          _SmallMetric(label: 'Riserve', value: _money(capital['reserves_eur'])),
          _SmallMetric(label: 'Spese previste', value: _money(capital['planned_expenses_eur'])),
          _SmallMetric(label: 'Acquisti approvati', value: _money(capital['approved_purchases_eur'])),
        ]),
      ]),
    );
  }

  Widget _budgetCards() => Wrap(
        spacing: 10,
        runSpacing: 10,
        children: [
          for (final budget in controller.budgets)
            SizedBox(width: 158, child: GlassCard(child: _Metric(
              label: budget['category'] == 'ai_monthly' ? 'Budget AI · mese' : 'Infrastruttura · mese',
              value: _money(budget['remaining_eur']),
              detail: 'Residuo su ${_money(budget['limit_eur'])}',
            ))),
        ],
      );

  Future<void> _openCustomization() async {
    await showModalBottomSheet<void>(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (sheetContext) => StatefulBuilder(
        builder: (context, sheetSetState) => Padding(
          padding: const EdgeInsets.all(14),
          child: GlassCard(child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Personalizza la panoramica',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
              const SizedBox(height: 8),
              const Text('Le informazioni finanziarie e gli avvisi di sicurezza restano sempre disponibili.',
                style: TextStyle(fontSize: 12, color: Color(0xFF64748B))),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const Text('Mostra stato dei bot'),
                value: _showBotsOnHome,
                onChanged: (value) {
                  setState(() => _showBotsOnHome = value);
                  sheetSetState(() {});
                },
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const Text('Mostra acquisti da approvare'),
                value: _showPurchasesOnHome,
                onChanged: (value) {
                  setState(() => _showPurchasesOnHome = value);
                  sheetSetState(() {});
                },
              ),
              Align(alignment: Alignment.centerRight, child: TextButton(
                onPressed: () {
                  setState(() {
                    _showBotsOnHome = true;
                    _showPurchasesOnHome = true;
                  });
                  sheetSetState(() {});
                },
                child: const Text('Ripristina layout'),
              )),
            ],
          )),
        ),
      ),
    );
  }

  Future<void> _confirmPurchase(Map request, bool approve) async {
    final product = request['product_reference']?.toString() ?? 'Prodotto';
    final vendor = request['vendor']?.toString() ?? 'Venditore';
    final amount = _money(request['amount_eur']);
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: Text(approve ? 'Confermi l’approvazione?' : 'Rifiuti la richiesta?'),
        content: Text(approve
          ? 'Autorizzi $product da $vendor per $amount. Il capitale viene riservato. Nessun ordine o pagamento sarà eseguito.'
          : 'La richiesta per $product da $vendor viene rifiutata. Nessun ordine o pagamento sarà eseguito.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext, false), child: const Text('Annulla')),
          FilledButton(onPressed: () => Navigator.pop(dialogContext, true),
            child: Text(approve ? 'Conferma approvazione' : 'Conferma rifiuto')),
        ],
      ),
    );
    if (confirmed == true && mounted) {
      final id = request['id']?.toString();
      if (id == null) return;
      if (approve) {
        final approvalHash = request['request_hash']?.toString();
        if (approvalHash == null || !RegExp(r'^[a-fA-F0-9]{64}
      } else {
        await controller.rejectPurchase(id);
      }
    }
  }
}

class _SystemAlertCard extends StatelessWidget {
  const _SystemAlertCard({required this.alert, required this.onAcknowledge});
  final Map alert;
  final VoidCallback? onAcknowledge;

  @override
  Widget build(BuildContext context) {
    final severity = alert['severity']?.toString() ?? 'warning';
    final status = alert['status']?.toString() ?? 'unknown';
    final color = severity == 'critical'
        ? const Color(0xFFB54747)
        : severity == 'warning'
            ? const Color(0xFF9A6B25)
            : const Color(0xFF526B91);
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: GlassCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(children: [
              Icon(Icons.notifications_active_outlined, color: color),
              const SizedBox(width: 8),
              Expanded(child: Text(
                alert['alert_name']?.toString() ?? 'Avviso di sistema',
                style: const TextStyle(fontWeight: FontWeight.w700),
              )),
              Text(status, style: TextStyle(fontSize: 11, color: color)),
            ]),
            const SizedBox(height: 8),
            Text(alert['summary']?.toString() ?? 'Dettagli non disponibili'),
            if ((alert['description']?.toString() ?? '').isNotEmpty) ...[
              const SizedBox(height: 5),
              Text(alert['description'].toString(),
                style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
            ],
            if (onAcknowledge != null) ...[
              const SizedBox(height: 10),
              Align(
                alignment: Alignment.centerRight,
                child: FilledButton.tonal(
                  onPressed: onAcknowledge,
                  child: const Text('Prendi in carico'),
                ),
              ),
            ],
          ],
        ),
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
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(label, style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
    const SizedBox(height: 9),
    Text(value, style: const TextStyle(fontSize: 23, fontWeight: FontWeight.w800)),
    const SizedBox(height: 5),
    Text(detail, style: const TextStyle(fontSize: 10, color: Color(0xFF8793A4))),
  ]);
}

class _SmallMetric extends StatelessWidget {
  const _SmallMetric({required this.label, required this.value});
  final String label;
  final String value;
  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(label, style: const TextStyle(fontSize: 10, color: Color(0xFF64748B))),
    Text(value, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700)),
  ]);
}

class _BudgetCard extends StatelessWidget {
  const _BudgetCard({required this.budget, required this.money});
  final dynamic budget;
  final String Function(dynamic) money;
  @override
  Widget build(BuildContext context) {
    final limit = double.tryParse(budget['limit_eur']?.toString() ?? '') ?? 0;
    final remaining = double.tryParse(budget['remaining_eur']?.toString() ?? '') ?? 0;
    final reserved = double.tryParse(budget['reserved_eur']?.toString() ?? '') ?? 0;
    final spent = double.tryParse(budget['spent_eur']?.toString() ?? '') ?? 0;
    final ratio = limit <= 0 ? 0.0 : ((spent + reserved) / limit).clamp(0.0, 1.0).toDouble();
    return GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(budget['category'] == 'ai_monthly' ? 'Intelligenza artificiale' : 'Infrastruttura',
        style: const TextStyle(fontWeight: FontWeight.w700)),
      const SizedBox(height: 10),
      Text(money(remaining), style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
      Text('Disponibile su ${money(limit)}',
        style: const TextStyle(fontSize: 11, color: Color(0xFF64748B))),
      const SizedBox(height: 10),
      ClipRRect(borderRadius: BorderRadius.circular(8),
        child: LinearProgressIndicator(value: ratio, minHeight: 7, backgroundColor: Colors.white)),
      const SizedBox(height: 8),
      Text('Speso ${money(spent)} · Prenotato ${money(reserved)}',
        style: const TextStyle(fontSize: 11, color: Color(0xFF64748B))),
    ]));
  }
}

class _BotRow extends StatelessWidget {
  const _BotRow({required this.bot, this.showDescription = false, this.onToggle});
  final dynamic bot;
  final bool showDescription;
  final ValueChanged<bool>? onToggle;
  @override
  Widget build(BuildContext context) {
    final enabled = bot is Map && bot['enabled'] == true;
    final name = bot is Map ? (bot['name']?.toString() ?? 'Bot') : 'Bot';
    final status = bot is Map ? (bot['status']?.toString() ?? 'inactive') : 'inactive';
    final description = bot is Map ? bot['description']?.toString() : null;
    return ListTile(
      leading: const Icon(Icons.smart_toy_outlined, color: Color(0xFF526B91)),
      title: Text(name, style: const TextStyle(fontWeight: FontWeight.w600)),
      subtitle: Text(showDescription && description != null ? '$status · $description' : status,
        maxLines: showDescription ? 4 : 1, overflow: TextOverflow.ellipsis,
        style: const TextStyle(fontSize: 11)),
      trailing: onToggle != null
          ? Switch(value: enabled, onChanged: onToggle)
          : Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
              decoration: BoxDecoration(
                color: enabled ? const Color(0xFFE5F3EC) : const Color(0xFFEEF1F5),
                borderRadius: BorderRadius.circular(20)),
              child: Text(enabled ? 'Attivo' : 'Inattivo',
                style: TextStyle(fontSize: 11,
                  color: enabled ? const Color(0xFF35745B) : const Color(0xFF64748B))),
            ),
    );
  }
}

class _PurchaseCard extends StatelessWidget {
  const _PurchaseCard({required this.request, required this.onApprove, required this.onReject});
  final Map request;
  final VoidCallback? onApprove;
  final VoidCallback? onReject;
  @override
  Widget build(BuildContext context) {
    final pending = request['status'] == 'pending';
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Text(request['product_reference']?.toString() ?? 'Prodotto',
            style: const TextStyle(fontWeight: FontWeight.w700))),
          Text(request['status']?.toString() ?? '—',
            style: TextStyle(fontSize: 11, color: pending ? const Color(0xFF9A6B25) : const Color(0xFF64748B))),
        ]),
        const SizedBox(height: 5),
        Text(request['vendor']?.toString() ?? 'Venditore non indicato',
          style: const TextStyle(color: Color(0xFF64748B), fontSize: 12)),
        const SizedBox(height: 5),
        Text('Quantità: ${request['quantity']?.toString() ?? '—'}',
          style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
        const SizedBox(height: 8),
        Text('${request['amount_eur']?.toString() ?? '—'} €',
          style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
        if (pending) ...[
          const SizedBox(height: 12),
          Wrap(spacing: 8, runSpacing: 8, children: [
            FilledButton.tonal(onPressed: onReject, child: const Text('Rifiuta')),
            FilledButton(onPressed: onApprove, child: const Text('Approva')),
          ]),
          const SizedBox(height: 6),
          const Text('L’approvazione riserva il capitale ma non invia ordini né pagamenti.',
            style: TextStyle(fontSize: 11, color: Color(0xFF64748B))),
        ],
      ])),
    );
  }
}
).hasMatch(approvalHash)) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Richiesta senza impronta valida. Aggiorna i dati prima di approvare.')),
          );
          await controller.refreshDashboard();
          return;
        }
        await controller.approvePurchase(id, approvalHash);
      } else {
        await controller.rejectPurchase(id);
      }
    }
  }
}

class _SystemAlertCard extends StatelessWidget {
  const _SystemAlertCard({required this.alert, required this.onAcknowledge});
  final Map alert;
  final VoidCallback? onAcknowledge;

  @override
  Widget build(BuildContext context) {
    final severity = alert['severity']?.toString() ?? 'warning';
    final status = alert['status']?.toString() ?? 'unknown';
    final color = severity == 'critical'
        ? const Color(0xFFB54747)
        : severity == 'warning'
            ? const Color(0xFF9A6B25)
            : const Color(0xFF526B91);
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: GlassCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(children: [
              Icon(Icons.notifications_active_outlined, color: color),
              const SizedBox(width: 8),
              Expanded(child: Text(
                alert['alert_name']?.toString() ?? 'Avviso di sistema',
                style: const TextStyle(fontWeight: FontWeight.w700),
              )),
              Text(status, style: TextStyle(fontSize: 11, color: color)),
            ]),
            const SizedBox(height: 8),
            Text(alert['summary']?.toString() ?? 'Dettagli non disponibili'),
            if ((alert['description']?.toString() ?? '').isNotEmpty) ...[
              const SizedBox(height: 5),
              Text(alert['description'].toString(),
                style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
            ],
            if (onAcknowledge != null) ...[
              const SizedBox(height: 10),
              Align(
                alignment: Alignment.centerRight,
                child: FilledButton.tonal(
                  onPressed: onAcknowledge,
                  child: const Text('Prendi in carico'),
                ),
              ),
            ],
          ],
        ),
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
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(label, style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
    const SizedBox(height: 9),
    Text(value, style: const TextStyle(fontSize: 23, fontWeight: FontWeight.w800)),
    const SizedBox(height: 5),
    Text(detail, style: const TextStyle(fontSize: 10, color: Color(0xFF8793A4))),
  ]);
}

class _SmallMetric extends StatelessWidget {
  const _SmallMetric({required this.label, required this.value});
  final String label;
  final String value;
  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(label, style: const TextStyle(fontSize: 10, color: Color(0xFF64748B))),
    Text(value, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700)),
  ]);
}

class _BudgetCard extends StatelessWidget {
  const _BudgetCard({required this.budget, required this.money});
  final dynamic budget;
  final String Function(dynamic) money;
  @override
  Widget build(BuildContext context) {
    final limit = double.tryParse(budget['limit_eur']?.toString() ?? '') ?? 0;
    final remaining = double.tryParse(budget['remaining_eur']?.toString() ?? '') ?? 0;
    final reserved = double.tryParse(budget['reserved_eur']?.toString() ?? '') ?? 0;
    final spent = double.tryParse(budget['spent_eur']?.toString() ?? '') ?? 0;
    final ratio = limit <= 0 ? 0.0 : ((spent + reserved) / limit).clamp(0.0, 1.0).toDouble();
    return GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(budget['category'] == 'ai_monthly' ? 'Intelligenza artificiale' : 'Infrastruttura',
        style: const TextStyle(fontWeight: FontWeight.w700)),
      const SizedBox(height: 10),
      Text(money(remaining), style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
      Text('Disponibile su ${money(limit)}',
        style: const TextStyle(fontSize: 11, color: Color(0xFF64748B))),
      const SizedBox(height: 10),
      ClipRRect(borderRadius: BorderRadius.circular(8),
        child: LinearProgressIndicator(value: ratio, minHeight: 7, backgroundColor: Colors.white)),
      const SizedBox(height: 8),
      Text('Speso ${money(spent)} · Prenotato ${money(reserved)}',
        style: const TextStyle(fontSize: 11, color: Color(0xFF64748B))),
    ]));
  }
}

class _BotRow extends StatelessWidget {
  const _BotRow({required this.bot, this.showDescription = false, this.onToggle});
  final dynamic bot;
  final bool showDescription;
  final ValueChanged<bool>? onToggle;
  @override
  Widget build(BuildContext context) {
    final enabled = bot is Map && bot['enabled'] == true;
    final name = bot is Map ? (bot['name']?.toString() ?? 'Bot') : 'Bot';
    final status = bot is Map ? (bot['status']?.toString() ?? 'inactive') : 'inactive';
    final description = bot is Map ? bot['description']?.toString() : null;
    return ListTile(
      leading: const Icon(Icons.smart_toy_outlined, color: Color(0xFF526B91)),
      title: Text(name, style: const TextStyle(fontWeight: FontWeight.w600)),
      subtitle: Text(showDescription && description != null ? '$status · $description' : status,
        maxLines: showDescription ? 4 : 1, overflow: TextOverflow.ellipsis,
        style: const TextStyle(fontSize: 11)),
      trailing: onToggle != null
          ? Switch(value: enabled, onChanged: onToggle)
          : Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
              decoration: BoxDecoration(
                color: enabled ? const Color(0xFFE5F3EC) : const Color(0xFFEEF1F5),
                borderRadius: BorderRadius.circular(20)),
              child: Text(enabled ? 'Attivo' : 'Inattivo',
                style: TextStyle(fontSize: 11,
                  color: enabled ? const Color(0xFF35745B) : const Color(0xFF64748B))),
            ),
    );
  }
}

class _PurchaseCard extends StatelessWidget {
  const _PurchaseCard({required this.request, required this.onApprove, required this.onReject});
  final Map request;
  final VoidCallback? onApprove;
  final VoidCallback? onReject;
  @override
  Widget build(BuildContext context) {
    final pending = request['status'] == 'pending';
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: GlassCard(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Text(request['product_reference']?.toString() ?? 'Prodotto',
            style: const TextStyle(fontWeight: FontWeight.w700))),
          Text(request['status']?.toString() ?? '—',
            style: TextStyle(fontSize: 11, color: pending ? const Color(0xFF9A6B25) : const Color(0xFF64748B))),
        ]),
        const SizedBox(height: 5),
        Text(request['vendor']?.toString() ?? 'Venditore non indicato',
          style: const TextStyle(color: Color(0xFF64748B), fontSize: 12)),
        const SizedBox(height: 5),
        Text('Quantità: ${request['quantity']?.toString() ?? '—'}',
          style: const TextStyle(fontSize: 12, color: Color(0xFF64748B))),
        const SizedBox(height: 8),
        Text('${request['amount_eur']?.toString() ?? '—'} €',
          style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
        if (pending) ...[
          const SizedBox(height: 12),
          Wrap(spacing: 8, runSpacing: 8, children: [
            FilledButton.tonal(onPressed: onReject, child: const Text('Rifiuta')),
            FilledButton(onPressed: onApprove, child: const Text('Approva')),
          ]),
          const SizedBox(height: 6),
          const Text('L’approvazione riserva il capitale ma non invia ordini né pagamenti.',
            style: TextStyle(fontSize: 11, color: Color(0xFF64748B))),
        ],
      ])),
    );
  }
}
