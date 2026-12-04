import 'package:flutter/material.dart';
import '../app_controller.dart';
import '../widgets/glass_card.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key, required this.controller});
  final RessaiController controller;
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _server = TextEditingController(text: const String.fromEnvironment('RESSAI_API_URL'));
  final _email = TextEditingController();
  final _password = TextEditingController();
  bool _obscure = true;

  @override
  void dispose() {
    _server.dispose();
    _email.dispose();
    _password.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    FocusScope.of(context).unfocus();
    await widget.controller.signIn(
      serverUrl: _server.text,
      email: _email.text,
      password: _password.text,
    );
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        body: Stack(
          children: [
            const Positioned.fill(child: RessaiBackdrop()),
            SafeArea(
              child: Center(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(24),
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 430),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        const Icon(Icons.blur_on_rounded, size: 48, color: Color(0xFF526B91)),
                        const SizedBox(height: 12),
                        const Text('RESSAI',
                            textAlign: TextAlign.center,
                            style: TextStyle(fontSize: 28, letterSpacing: 5, fontWeight: FontWeight.w800)),
                        const SizedBox(height: 6),
                        const Text('Intelligent Business Automation',
                            textAlign: TextAlign.center,
                            style: TextStyle(color: Color(0xFF718096))),
                        const SizedBox(height: 34),
                        GlassCard(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              const Text('Accedi al tuo spazio',
                                  style: TextStyle(fontSize: 21, fontWeight: FontWeight.w700)),
                              const SizedBox(height: 20),
                              TextField(
                                controller: _server,
                                keyboardType: TextInputType.url,
                                autocorrect: false,
                                decoration: const InputDecoration(
                                  labelText: 'Indirizzo del server',
                                  hintText: 'https://api.tuodominio.it',
                                  prefixIcon: Icon(Icons.dns_outlined),
                                ),
                              ),
                              const SizedBox(height: 12),
                              TextField(
                                controller: _email,
                                keyboardType: TextInputType.emailAddress,
                                autocorrect: false,
                                decoration: const InputDecoration(
                                  labelText: 'Email',
                                  prefixIcon: Icon(Icons.alternate_email),
                                ),
                              ),
                              const SizedBox(height: 12),
                              TextField(
                                controller: _password,
                                obscureText: _obscure,
                                onSubmitted: (_) => _submit(),
                                decoration: InputDecoration(
                                  labelText: 'Password',
                                  prefixIcon: const Icon(Icons.lock_outline),
                                  suffixIcon: IconButton(
                                    onPressed: () => setState(() => _obscure = !_obscure),
                                    icon: Icon(_obscure ? Icons.visibility_outlined : Icons.visibility_off_outlined),
                                  ),
                                ),
                              ),
                              if (widget.controller.error != null) ...[
                                const SizedBox(height: 14),
                                Text(widget.controller.error!,
                                    style: const TextStyle(color: Color(0xFFB54747))),
                              ],
                              const SizedBox(height: 20),
                              FilledButton(
                                onPressed: widget.controller.isLoading ? null : _submit,
                                child: widget.controller.isLoading
                                    ? const SizedBox(
                                        height: 19, width: 19,
                                        child: CircularProgressIndicator(strokeWidth: 2),
                                      )
                                    : const Text('Accedi'),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 18),
                        const Text(
                          'Connessione protetta. Gli acquisti e i pagamenti reali restano disabilitati.',
                          textAlign: TextAlign.center,
                          style: TextStyle(fontSize: 12, color: Color(0xFF718096), height: 1.5),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ],
        ),
      );
}
