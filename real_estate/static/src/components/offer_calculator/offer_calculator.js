/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { registry } from "@web/core/registry";
import { session } from "@web/session";

export class OfferCalculator extends Component {
    setup(){
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.action = useService("action");

        this.state = useState({
            isLoading: true,
            isSubmitting: false,
            errorMessage: "",
            properties: [],
            selectedPropertyId: false,
            expectedPrice: 0,
            offerPrice: 0,
            discountPercent: 0,
            diffAmount: 0,

        });
        onWillStart(async () => {
            await this.fetchProperties();
        });
    }

    async fetchProperties(){
        try {
            this.state.isLoading = true;
            const props = await this.orm.searchRead(
                "estate.property",
                [["state","in",["new","offer_received"]]],
                ["name","expected_price"]
            );
            this.state.properties = props;

            if(props.length >0){
                this.selectProperty(props[0].id);
            } else {
                this.state.errorMessage = "Không có nhà đang bán";
            }
        }

        catch(error){
            this.state.errorMessage = "Lỗi khi tải dữ liệu";
            console.error(error);
        }
        finally{
            this.state.isLoading = false;
        }
    }
    
    onPropertyChange(ev){
        this.selectProperty(parseInt(ev.target.value));
    }

    selectProperty(id){
        const prop = this.state.properties.find(p => p.id === id);
        if(prop){
            this.state.selectedPropertyId = id;
            this.state.expectedPrice = prop.expected_price;
            this.state.offerPrice = prop.expected_price*0.9;
            this.calculate();
        }
    }

    onOfferPriceChange(ev){
        const newVal = parseFloat(ev.target.value);
        this.state.offerPrice = isNaN(newVal) ? 0 : newVal;
        this.calculate();
    }

    calculate(){
        if(this.state.expectedPrice > 0){
            this.state.diffAmount = this.state.expectedPrice - this.state.offerPrice;
            this.state.discountPercent = (this.state.diffAmount / this.state.expectedPrice) * 100;   
        } else {
            this.state.discountPercent =0;
            this.state.diffAmount = 0;
        }
    }

    formatCurrency(value){
        return new Intl.NumberFormat('vi-VN',{style:'currency', currency:'VND'}).format(value);
    }

    async submitOffer(){
        if(this.state.offerPrice <= 0){
            this.state.errorMessage = "Giá đề nghị phải lớn hơn 0";
            return;
        }
        try{
            this.state.isSubmitting = true;
            await this.orm.create("estate.property.offer",[{
                property_id: this.state.selectedPropertyId,
                price: this.state.offerPrice,
                validity: 7,
                partner_id: session.partner_id,
            }]);
            this.notification.add("Đề nghị đã được gửi thành công", {type:"success"});
        }
        catch(error){
            this.notification.add("Có lỗi, giá offer có thể đang thấp hơn offer hiện tại", {type:"error"});
            console.error("Error submitting offer:", error);
        }
        finally{
            this.state.isSubmitting = false;
        }
    }  
}

OfferCalculator.template = "real_estate.offer_calculator";
registry.category("actions").add("real_estate.offer_calculator_action", OfferCalculator); 
