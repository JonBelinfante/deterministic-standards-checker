// java-kind: library

package com.example;

public class TwoStepChain {
    public boolean ready(Order order) {
        return order != null && order.customer() != null;
    }
}
