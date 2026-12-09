"""
Tests for reports API endpoints (quarterly performance and monthly trends).
"""
import pytest

QUARTER_MONTHS = {
    "Q1-2025": ("2025-01", "2025-02", "2025-03"),
    "Q2-2025": ("2025-04", "2025-05", "2025-06"),
    "Q3-2025": ("2025-07", "2025-08", "2025-09"),
    "Q4-2025": ("2025-10", "2025-11", "2025-12"),
}


def _orders(client, query=""):
    response = client.get(f"/api/orders{query}")
    assert response.status_code == 200
    return response.json()


def _quarter_of(order_date):
    for quarter, months in QUARTER_MONTHS.items():
        if order_date[:7] in months:
            return quarter
    return None


class TestQuarterlyReportsEndpoint:
    """Test suite for GET /api/reports/quarterly."""

    def test_get_quarterly_reports(self, client):
        """Test getting unfiltered quarterly reports."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        for quarter in data:
            for field in ("quarter", "total_orders", "total_revenue",
                          "delivered_orders", "avg_order_value", "fulfillment_rate"):
                assert field in quarter
            assert quarter["quarter"] in QUARTER_MONTHS
            assert isinstance(quarter["total_orders"], int)
            assert quarter["total_orders"] > 0
            assert 0 <= quarter["fulfillment_rate"] <= 100

    def test_quarterly_reports_sorted(self, client):
        """Test that quarters are returned in chronological order."""
        data = client.get("/api/reports/quarterly").json()
        quarters = [q["quarter"] for q in data]
        assert quarters == sorted(quarters)

    def test_quarterly_reports_match_orders(self, client):
        """Test that unfiltered quarterly totals match the raw orders."""
        orders = _orders(client)
        data = client.get("/api/reports/quarterly").json()

        for quarter in data:
            in_quarter = [o for o in orders if _quarter_of(o["order_date"]) == quarter["quarter"]]
            assert quarter["total_orders"] == len(in_quarter)
            assert abs(quarter["total_revenue"] - sum(o["total_value"] for o in in_quarter)) < 0.01

    def test_quarterly_avg_and_fulfillment_calculation(self, client):
        """Test the derived average order value and fulfillment rate."""
        data = client.get("/api/reports/quarterly").json()

        for quarter in data:
            expected_avg = round(quarter["total_revenue"] / quarter["total_orders"], 2)
            expected_rate = round(quarter["delivered_orders"] / quarter["total_orders"] * 100, 1)
            assert abs(quarter["avg_order_value"] - expected_avg) < 0.01
            assert abs(quarter["fulfillment_rate"] - expected_rate) < 0.01

    @pytest.mark.parametrize("query", [
        "?warehouse=Tokyo",
        "?category=Sensors",
        "?status=Delivered",
        "?warehouse=London&category=Sensors&status=Shipped",
    ])
    def test_get_quarterly_reports_filtered(self, client, query):
        """Test that each filter, and a combination, narrows the quarterly totals."""
        filtered_orders = _orders(client, query)
        data = client.get(f"/api/reports/quarterly{query}").json()

        assert sum(q["total_orders"] for q in data) == len(filtered_orders)
        for quarter in data:
            in_quarter = [o for o in filtered_orders if _quarter_of(o["order_date"]) == quarter["quarter"]]
            assert quarter["total_orders"] == len(in_quarter)
            assert abs(quarter["total_revenue"] - sum(o["total_value"] for o in in_quarter)) < 0.01

    def test_quarterly_reports_filter_changes_result(self, client):
        """Test that a warehouse filter returns fewer orders than no filter."""
        unfiltered = client.get("/api/reports/quarterly").json()
        filtered = client.get("/api/reports/quarterly?warehouse=Tokyo").json()

        assert sum(q["total_orders"] for q in filtered) < sum(q["total_orders"] for q in unfiltered)

    def test_quarterly_reports_category_case_insensitive(self, client):
        """Test that the category filter ignores case."""
        lower = client.get("/api/reports/quarterly?category=sensors").json()
        proper = client.get("/api/reports/quarterly?category=Sensors").json()
        assert lower == proper

    def test_quarterly_reports_all_means_no_filter(self, client):
        """Test that 'all' filter values return the unfiltered result."""
        unfiltered = client.get("/api/reports/quarterly").json()
        all_values = client.get(
            "/api/reports/quarterly?warehouse=all&category=all&status=all"
        ).json()
        assert all_values == unfiltered

    def test_quarterly_reports_no_matches(self, client):
        """Test that a filter matching nothing returns an empty list."""
        response = client.get("/api/reports/quarterly?warehouse=Nowhere")
        assert response.status_code == 200
        assert response.json() == []


class TestMonthlyTrendsEndpoint:
    """Test suite for GET /api/reports/monthly-trends."""

    def test_get_monthly_trends(self, client):
        """Test getting unfiltered monthly trends."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        for month in data:
            for field in ("month", "order_count", "revenue", "delivered_count"):
                assert field in month
            assert len(month["month"]) == 7 and month["month"][4] == "-"
            assert isinstance(month["order_count"], int)
            assert 0 <= month["delivered_count"] <= month["order_count"]

    def test_monthly_trends_sorted(self, client):
        """Test that months are returned in chronological order."""
        data = client.get("/api/reports/monthly-trends").json()
        months = [m["month"] for m in data]
        assert months == sorted(months)

    @pytest.mark.parametrize("query", [
        "",
        "?warehouse=San Francisco",
        "?category=Power Supplies",
        "?status=Backordered",
        "?warehouse=Tokyo&category=Sensors&status=Delivered",
    ])
    def test_get_monthly_trends_filtered(self, client, query):
        """Test that monthly trends match the orders returned by the same filters."""
        filtered_orders = _orders(client, query)
        data = client.get(f"/api/reports/monthly-trends{query}").json()

        assert sum(m["order_count"] for m in data) == len(filtered_orders)
        for month in data:
            in_month = [o for o in filtered_orders if o["order_date"][:7] == month["month"]]
            assert month["order_count"] == len(in_month)
            assert abs(month["revenue"] - sum(o["total_value"] for o in in_month)) < 0.01

    def test_monthly_trends_ignore_month_param(self, client):
        """Test that the trend always spans all months; a month param is not applied."""
        unfiltered = client.get("/api/reports/monthly-trends").json()
        with_month = client.get("/api/reports/monthly-trends?month=2025-03").json()
        assert with_month == unfiltered

    def test_monthly_trends_no_matches(self, client):
        """Test that a filter matching nothing returns an empty list."""
        response = client.get("/api/reports/monthly-trends?category=Nonexistent")
        assert response.status_code == 200
        assert response.json() == []
