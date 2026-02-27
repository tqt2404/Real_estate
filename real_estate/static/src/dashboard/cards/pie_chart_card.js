/** @odoo-module **/
import { Component, onWillStart, useRef, onMounted, onWillUnmount } from "@odoo/owl";
import { loadJS } from "@web/core/assets";
import { useService } from "@web/core/utils/hooks";

export class PieChartCard extends Component {
    static template = "real_estate.PieChartCard";
    
    setup() {
        this.canvasRef = useRef("canvas");
        this.actionService = useService("action"); // Thêm Action Service để chuyển trang
        
        onWillStart(async () => {
            await loadJS("/web/static/lib/Chart/Chart.js");
        });

        onMounted(() => { this.renderChart(); });
        onWillUnmount(() => { if (this.chart) this.chart.destroy(); });
    }

    renderChart() {
        const dataArray = this.props.data || [];
        const labels = dataArray.map(d => d.label);
        const values = dataArray.map(d => d.value);
        const keys = dataArray.map(d => d.key); // Chìa khóa để filter domain

        this.chart = new window.Chart(this.canvasRef.el, {
            type: "pie",
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: ["#3498db", "#2ecc71", "#e74c3c", "#f1c40f", "#9b59b6"],
                }],
            },
            options: { 
                responsive: true, 
                maintainAspectRatio: false,
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        const selectedStateKey = keys[index];
                        this.actionService.doAction({
                            type: "ir.actions.act_window",
                            name: "Chi tiết trạng thái: " + labels[index],
                            res_model: "estate.property",
                            view_mode: "list,form",
                            views: [[false, "list"], [false, "form"]],
                            domain: [["state", "=", selectedStateKey]], // Filter chuẩn
                        });
                    }
                }
            }
        });
    }
}