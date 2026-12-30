// java-kind: application

package com.example;

public class ApplicationKind {
    public boolean ready(Order order) {
        return order != null && order.customer() != null;
    }
}
