// java-kind: library

package com.example;

public class SingleNullTest {
    public boolean open(Order order) {
        return order != null && order.isOpen();
    }

    public boolean noCustomer(Order order) {
        return order != null && order.customer() == null;
    }
}
