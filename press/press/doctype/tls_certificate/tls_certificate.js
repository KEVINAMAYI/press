// Copyright (c) 2020, Frappe and contributors
// For license information, please see license.txt

frappe.ui.form.on('TLS Certificate', {
	refresh: function (frm) {
		// Buttons for callback triggers
		if (frm.doc.wildcard) {
			frm.add_custom_button(__('Trigger Server Setup Callback'), () => {
				frm.call({
					method: 'trigger_server_tls_setup_callback',
					doc: frm.doc,
					callback: () => frm.refresh(),
				});
			});
		} else {
			frm.add_custom_button(__('Trigger Site Domain Callback'), () => {
				frm.call({
					method: 'trigger_site_domain_callback',
					doc: frm.doc,
					callback: () => frm.refresh(),
				});
			});
		}

		frm.trigger('show_obtain_certificate');
		frm.trigger('toggle_read_only');
		frm.trigger('toggle_hidden');
		frm.trigger('toggle_copy_private_key');
	},

	provider: function (frm) {
		frm.trigger('show_obtain_certificate');
		frm.trigger('toggle_read_only');
		frm.trigger('toggle_hidden');
		frm.trigger('toggle_copy_private_key');
	},

	wildcard: function (frm) {
		frm.trigger('toggle_read_only');
		frm.trigger('toggle_hidden');
		frm.trigger('toggle_copy_private_key');
	},

	// Copy Private Key button
	toggle_copy_private_key: function (frm) {
		if (!frm.doc.wildcard) {
			frm.add_custom_button('Copy Private Key', () => {
				frappe.confirm(
					`Are you sure you want to copy the private key?
					You should ONLY do this for custom domains.
					Notify the user of their responsibility.`,
					() => frappe.utils.copy_to_clipboard(frm.doc.private_key),
				);
			});
		} else {
			// If wildcard + Let's Encrypt → No private key copying
			if (frm.doc.provider === "Let's Encrypt") {
				frm.remove_custom_button('Copy Private Key');
			}
		}
	},

	// Show the "Obtain Certificate" button based on provider
	show_obtain_certificate: function (frm) {
		let providers_with_auto_issue = [
			"Let's Encrypt"  // ✅ Only Let's Encrypt supports auto-issuance
		];

		if (providers_with_auto_issue.includes(frm.doc.provider)) {
			frm.add_custom_button(__('Obtain Certificate'), () => {
				frm.call({
					method: 'obtain_certificate',
					doc: frm.doc,
					callback: () => frm.refresh(),
				});
			});
		} else {
			frm.remove_custom_button(__('Obtain Certificate'));
		}
	},

	// Make fields read-only for Let's Encrypt (same logic as original)
	toggle_read_only: function (frm) {
		let fields = [
			'certificate',
			'private_key',
			'intermediate_chain',
			'full_chain',
			'issued_on',
			'expires_on',
			'team',
		];

		let readonly = frm.doc.provider === "Let's Encrypt";

		fields.forEach((field) => {
			frm.set_df_property(field, 'read_only', readonly);
			frm.refresh_field(field);
		});
	},

	// Hide private_key for Let's Encrypt only
	toggle_hidden: function (frm) {
		frm.set_df_property(
			'private_key',
			'hidden',
			frm.doc.provider === "Let's Encrypt",
		);
		frm.refresh_field('private_key');
	},
});