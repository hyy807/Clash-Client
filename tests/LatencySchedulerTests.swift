import Foundation

private actor ResultRecorder {
    private(set) var outcomes: [LatencyProbeOutcome] = []
    func record(_ event: LatencyProbeEvent) {
        if case .result(let result) = event { outcomes.append(result.outcome) }
    }
}

@main struct LatencySchedulerTests {
    static func main() async {
        var policy = LatencyProbePolicy(maxConcurrentProbes: 1)
        policy.fixedConcurrentProbes = 1
        policy.deferredRetryInitialNanoseconds = 1_000_000
        policy.deferredRetryMaxNanoseconds = 2_000_000
        policy.deferredRetryWindowNanoseconds = 20_000_000
        let recorder = ResultRecorder()
        let plan = LatencyProbePlan(groups: [
            LatencyProbeGroup(name: "manual", members: ["HK-TEST"], selectedName: "HK-TEST")
        ])
        let summary = await LatencyProbeScheduler.run(
            runID: 1,
            plan: plan,
            policy: policy,
            onEvent: { await recorder.record($0) },
            probe: { _ in .deferred }
        )
        precondition(summary.completedCount == 1, "deferred probe never reached a terminal result")
        let outcomes = await recorder.outcomes
        precondition(outcomes == [.deferred], "unexpected outcomes: \(outcomes)")
        print("Deferred latency probes finish with one terminal outcome")
    }
}
