// java-kind: library

package com.example;

public class FieldAccessChain {
    public String pick(Order order, String fallback) {
        return order.customer.name != null ? order.customer.name : fallback;
    }

    public String own(String fallback) {
        return this.customer.name == null ? fallback : this.customer.name;
    }
}
