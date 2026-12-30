// java-kind: test

package com.example;

public class TestKindNotJudgedTest {
    public boolean ready(Order order) {
        return order != null && order.customer() != null;
    }
}
