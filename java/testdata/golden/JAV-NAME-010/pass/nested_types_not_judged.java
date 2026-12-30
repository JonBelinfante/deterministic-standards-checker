// java-kind: test

package com.example;

public class NestedTypesNotJudgedTest {
    @Nested
    class WhenEmpty {
        @Test
        void addsOne() {
        }
    }

    static class Fixture {
    }
}
