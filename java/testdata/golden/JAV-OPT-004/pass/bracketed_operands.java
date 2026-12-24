// java-kind: library

package com.example;

public class BracketedOperands {
    public boolean first(Order order) {
        return (order != null) && order.customer() != null;
    }

    public boolean last(Order order) {
        return order != null && (order.customer() != null);
    }
}
