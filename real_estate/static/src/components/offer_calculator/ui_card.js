/** @odoo-module **/

import { Component } from "@odoo/owl";

export class UiCard extends Component {
    static props = {
        title: {type:String},
        icon: {type:String, optional:true},
        slots: {type:Object}
    };
}

UiCard.template="real_estate.ui_card";
