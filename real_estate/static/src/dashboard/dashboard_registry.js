/** @odoo-module **/
import { registry } from "@web/core/registry";
import { StatCard } from "./cards/stat_card";
import { PieChartCard } from "./cards/pie_chart_card";
import { RecentOffersCard } from "./cards/recent_offers_card"; // Import bảng mới
import { _t } from "@web/core/l10n/translation";

export const dashboardItemsRegistry = registry.category("real_estate_dashboard_items");

// width: 4 tương đương với 1/3 chiều ngang màn hình (hệ 12 cột Bootstrap)
dashboardItemsRegistry.add("total_properties", {
    Component: StatCard,
    width: 4, 
    props: (data) => ({ 
        title: _t("Tổng BĐS Đang Bán"), 
        value: data.total_properties || 0,
        trend: data.trend_percent,
        icon: "fa-building"
    }),
});

dashboardItemsRegistry.add("total_revenue", {
    Component: StatCard,
    width: 4,
    props: (data) => ({ 
        title: _t("Tổng giá trị kỳ vọng"), 
        value: data.total_revenue || 0,
        isCurrency: true, // Bật format tiền VNĐ
        icon: "fa-money"
    }),
});

dashboardItemsRegistry.add("total_sold", {
    Component: StatCard,
    width: 4,
    props: (data) => ({ 
        title: _t("Đã bán thành công"), 
        value: data.total_sold || 0,
        icon: "fa-check-circle"
    }),
});

// Biểu đồ tròn chiếm 5/12 chiều ngang
dashboardItemsRegistry.add("properties_pie_chart", {
    Component: PieChartCard,
    width: 5,
    props: (data) => ({ title: _t("Tỷ lệ theo Trạng thái"), data: data.pie_data || [] }),
});

// Bảng dữ liệu chiếm 7/12 chiều ngang
dashboardItemsRegistry.add("recent_offers", {
    Component: RecentOffersCard,
    width: 7,
    props: (data) => ({ title: _t("5 Đề xuất mới nhất"), data: data.recent_offers || [] }),
});