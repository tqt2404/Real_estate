/** @odoo-module **/
import { Component } from "@odoo/owl";

export class StatCard extends Component {
    static template = "real_estate.StatCard";
    setup() {
        this.Intl = Intl; 
    }
}