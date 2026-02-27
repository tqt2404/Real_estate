/** @odoo-module **/
import { Component, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { _t } from "@web/core/l10n/translation"; // Hỗ trợ đa ngôn ngữ

export class DashboardConfigDialog extends Component {
    static components = { Dialog };
    static template = "real_estate.DashboardConfigDialog";

    setup() {
        this.state = useState({
            disabledItems: [...this.props.disabledItems],
        });
    }

    onChange(itemId) {
        if (this.state.disabledItems.includes(itemId)) {
            this.state.disabledItems = this.state.disabledItems.filter((id) => id !== itemId);
        } else {
            this.state.disabledItems.push(itemId);
        }
    }

    onSave() {
        this.props.onSave(this.state.disabledItems);
        this.props.close();
    }
}