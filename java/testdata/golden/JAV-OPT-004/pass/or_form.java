// java-kind: library

package com.example;

public class OrForm {
    public boolean missing(Order order) {
        return order == null || order.customer() == null;
    }
}
