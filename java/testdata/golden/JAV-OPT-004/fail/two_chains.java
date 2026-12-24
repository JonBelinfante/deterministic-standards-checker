// java-kind: library

package com.example;

public class TwoChains {
    public boolean first(Order order) {
        return order != null && order.customer() != null;
    }

    public boolean second(Order order) {
        return order != null && order.id() != null;
    }
}
