// java-kind: test

package com.example;

@Disabled("ABC-130: the class")
public class ReasonsEverywhereTest {
    @Disabled("ABC-131: the field")
    private int count;

    @Disabled("ABC-132: the method")
    public void run() {
    }

    @Ignore("ABC-133: the nested class")
    static class Inner {
    }
}
