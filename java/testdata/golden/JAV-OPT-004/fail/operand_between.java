// java-kind: library

package com.example;

public class OperandBetween {
    public boolean ready(boolean open, Order order) {
        return order != null && open && order.customer() != null;
    }

    public boolean checked(Order order) {
        return order != null && order.isOpen() && order.customer() != null;
    }
}
