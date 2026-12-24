// java-kind: library

package com.example;

public class OperandAfter {
    public boolean ready(boolean open, Order order) {
        return order != null && order.customer() != null && open;
    }
}
