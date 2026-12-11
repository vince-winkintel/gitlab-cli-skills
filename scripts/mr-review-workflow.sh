#!/bin/bash
# MR Review Workflow Script
# Automates: checkout MR → run an allowlisted test command → post the result as a note.
# Approves only when --approve is given AND the tests passed.
#
# WARNING: running an MR's tests runs code written by the merge request author.
# Test scripts, install hooks and build files on the MR branch execute with
# whatever this shell can reach (glab credentials, SSH keys, exported tokens).
#
# This script calls glab itself (checkout, note, optional approve), so its
# environment cannot be credential-free. Run it only in a disposable container
# or VM whose sole credential is a throwaway, least-privilege token created for
# that sandbox, assume the MR's code can read that token, and pass --isolated
# to confirm that is where you are.

set -e

usage() {
    echo "Usage: $0 <MR_ID> [test_command] --isolated [--approve]" >&2
    echo "" >&2
    echo "  --isolated  Required. Confirms this is a disposable environment whose only" >&2
    echo "              credential is a throwaway, least-privilege token." >&2
    echo "  --approve   Also approve the MR when the tests pass. Off by default:" >&2
    echo "              a passing test run is not a review." >&2
    echo "" >&2
    echo "Example: $0 123 --isolated" >&2
    echo "Example: $0 123 'pnpm test' --isolated --approve" >&2
}

MR_ID=""
TEST_COMMAND=""
ISOLATED=false
APPROVE=false
POSITIONAL_COUNT=0

for arg in "$@"; do
    case "$arg" in
        --isolated) ISOLATED=true ;;
        --approve)  APPROVE=true ;;
        --*)
            echo "❌ Error: Unknown option: $arg" >&2
            usage
            exit 2
            ;;
        *)
            POSITIONAL_COUNT=$((POSITIONAL_COUNT + 1))
            case "$POSITIONAL_COUNT" in
                1) MR_ID="$arg" ;;
                2) TEST_COMMAND="$arg" ;;
                *)
                    echo "❌ Error: Unexpected argument: $arg" >&2
                    usage
                    exit 2
                    ;;
            esac
            ;;
    esac
done

TEST_COMMAND="${TEST_COMMAND:-npm test}"

if [ -z "$MR_ID" ]; then
    usage
    exit 2
fi

if [ "$ISOLATED" = false ]; then
    echo "❌ Refusing to run: this script runs code written by the merge request author." >&2
    echo "" >&2
    echo "The MR's test scripts, install hooks and build files would execute with" >&2
    echo "everything this shell can reach: glab credentials, SSH keys, exported tokens." >&2
    echo "Prefer the MR pipeline result (glab mr view $MR_ID) as evidence." >&2
    echo "" >&2
    echo "This script needs a glab login to check out, comment and approve. To run it," >&2
    echo "use a disposable container or VM whose only credential is a throwaway," >&2
    echo "least-privilege token, assume the MR's code can read that token, and pass" >&2
    echo "--isolated to confirm it." >&2
    exit 2
fi

# Validate MR_ID is numeric to prevent injection
if ! [[ "$MR_ID" =~ ^[0-9]+$ ]]; then
    echo "❌ Error: MR_ID must be a numeric value (got: $MR_ID)" >&2
    exit 1
fi

# Validate TEST_COMMAND against an allowlist so the argument cannot inject shell.
# eval is intentionally NOT used here. The allowlist does not make the tests
# themselves safe: an allowed command still runs MR-controlled code.
# See SECURITY.md.
ALLOWED_COMMANDS=("npm test" "pnpm test" "yarn test" "make test" "cargo test" "go test ./..." "bundle exec rspec" "pytest" "mvn test" "gradle test")
COMMAND_ALLOWED=false
for allowed in "${ALLOWED_COMMANDS[@]}"; do
    if [[ "$TEST_COMMAND" == "$allowed" ]]; then
        COMMAND_ALLOWED=true
        break
    fi
done

if [ "$COMMAND_ALLOWED" = false ]; then
    echo "❌ Error: Test command not in allowlist: '$TEST_COMMAND'" >&2
    echo "" >&2
    echo "Allowed commands:" >&2
    for cmd in "${ALLOWED_COMMANDS[@]}"; do
        echo "  - $cmd" >&2
    done
    echo "" >&2
    echo "To add a new command, update the ALLOWED_COMMANDS array in this script." >&2
    exit 1
fi

echo "🔄 Checking out MR !$MR_ID..."
glab mr checkout "$MR_ID"

echo "🧪 Running tests: $TEST_COMMAND"
if $TEST_COMMAND; then
    echo "✅ Tests passed!"

    if [ "$APPROVE" = true ]; then
        echo "📝 Adding approval comment..."
        glab mr note "$MR_ID" -m "✅ Tests passed locally - approving"

        echo "👍 Approving MR (--approve)..."
        glab mr approve "$MR_ID"

        echo "✨ Review complete - MR approved"
    else
        echo "📝 Adding result comment..."
        glab mr note "$MR_ID" -m "✅ Tests passed locally (not an approval)"

        echo "✨ Tests passed - MR not approved (pass --approve to approve after review)"
    fi
else
    echo "❌ Tests failed!"

    echo "📝 Adding failure comment..."
    glab mr note "$MR_ID" -m "❌ Tests failed locally - please review

Test command: \`$TEST_COMMAND\`

See output above for details."

    echo "⚠️  Review complete - MR not approved due to test failures"
    exit 1
fi
