// java-kind: library

package com.example;

import java.util.List;
import java.util.Map;

public class TypeArgumentsNotJudged {
    private List<Request> requests;
    private Map<String, Integer> counts;

    <T extends Number> void reset() {
    }

    static class Request {
    }
}
