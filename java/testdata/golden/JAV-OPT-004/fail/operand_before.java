// java-kind: library

package com.example;

public class OperandBefore {
    public boolean ready(boolean open, Order order) {
        return open && order != null && order.customer() != null;
    }
}
