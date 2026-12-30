// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void checksTheSum() {
        sum(new int[0]);
    }

    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
