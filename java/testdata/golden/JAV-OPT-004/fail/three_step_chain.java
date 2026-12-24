// java-kind: library

package com.example;

public class ThreeStepChain {
    public boolean ready(Order order) {
        return order != null && order.customer() != null && order.customer().address() != null;
    }
}
