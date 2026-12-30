// java-kind: library

package com.example;

public class InIfCondition {
    public void show(Order order) {
        if (order != null && order.customer() != null) {
            print(order);
        }
    }
}
