// java-kind: library

package com.example;

public class NestedIfs {
    public void show(Order order) {
        if (order != null) {
            if (order.customer() != null) {
                print(order);
            }
        }
    }
}
