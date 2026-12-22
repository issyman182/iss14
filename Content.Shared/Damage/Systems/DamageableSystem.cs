using System.Linq;
using Content.Shared.Chemistry;
using Content.Shared.Damage.Components;
using Content.Shared.Damage.Prototypes;
using Content.Shared.Explosion.EntitySystems;
using Content.Shared.FixedPoint;
using Content.Shared.Mobs.Systems;
using Robust.Shared.Configuration;
using Robust.Shared.Network;
using Robust.Shared.Prototypes;

// Shitmed Change
using Content.Shared._Shitmed.Body;
using Content.Shared._Shitmed.Medical.Surgery.Wounds.Components;
using Content.Shared._Shitmed.Medical.Surgery.Wounds.Systems;
using Content.Shared.Body.Components;
using Content.Shared.Body.Systems;
using Robust.Shared.Random;
using Robust.Shared.Timing;

namespace Content.Shared.Damage.Systems;

public sealed partial class DamageableSystem : EntitySystem
{
    [Dependency] private SharedAppearanceSystem _appearance = default!;
    [Dependency] private INetManager _netMan = default!;
    [Dependency] private MobThresholdSystem _mobThreshold = default!;
    [Dependency] private IConfigurationManager _config = default!;
    [Dependency] private SharedChemistryGuideDataSystem _chemistryGuideData = default!;
    [Dependency] private SharedExplosionSystem _explosion = default!;

    // Shitmed Dependencies
    [Dependency] private SharedBodySystem _body = default!;
    [Dependency] private WoundSystem _wounds = default!;
    [Dependency] private IRobustRandom _random = default!;
    [Dependency] private IComponentFactory _factory = default!;
    [Dependency] private IGameTiming _timing = default!;

    [Dependency] private EntityQuery<AppearanceComponent> _appearanceQuery = default!;
    [Dependency] private EntityQuery<DamageableComponent> _damageableQuery = default!;
    [Dependency] private EntityQuery<InjurableComponent> _injurableQuery = default!;

    // Shitmed Ent Queries
    [Dependency] private EntityQuery<BodyComponent> _bodyQuery = default!;
    [Dependency] private EntityQuery<WoundableComponent> _woundableQuery = default!;

    public float UniversalAllDamageModifier { get; private set; } = 1f;
    public float UniversalAllHealModifier { get; private set; } = 1f;
    public float UniversalMeleeDamageModifier { get; private set; } = 1f;
    public float UniversalProjectileDamageModifier { get; private set; } = 1f;
    public float UniversalHitscanDamageModifier { get; private set; } = 1f;
    public float UniversalReagentDamageModifier { get; private set; } = 1f;
    public float UniversalReagentHealModifier { get; private set; } = 1f;
    public float UniversalExplosionDamageModifier { get; private set; } = 1f;
    public float UniversalThrownDamageModifier { get; private set; } = 1f;
    public float UniversalTopicalsHealModifier { get; private set; } = 1f;
    public float UniversalMobDamageModifier { get; private set; } = 1f;

    private Dictionary<ProtoId<DamageContainerPrototype>, HashSet<ProtoId<DamageTypePrototype>>> _supportedTypesByContainer = new();

    private ProtoId<DamageGroupPrototype>[] _vitalOnlyDamageTypes = { "Airloss", "Toxin", "Genetic", "Metaphysical" }; // Goobstation

    // iss14: groups that no body part container supports. A part takes these when the container of its body does,
    // otherwise mobs like the hellspawn could never take the holy damage they are weak to.
    private ProtoId<DamageGroupPrototype>[] _bodyContainerDamageTypes = { "Metaphysical" };

    /// <summary>
    ///     If the damage in a DamageableComponent was changed this function should be called.
    /// </summary>
    /// <remarks>
    ///     This updates cached damage information, flags the component as dirty, and raises a damage changed event.
    ///     The damage changed event is used by other systems, such as damage thresholds.
    /// </remarks>
    private void OnEntityDamageChanged(
        Entity<DamageableComponent> ent,
        DamageSpecifier? damageDelta = null,
        bool interruptsDoAfters = true,
        EntityUid? origin = null,
        bool ignoreBlockers = false, // Shitmed Change
        DamageSpecifier? uncappedDamage = null // Goobstation
    )
    {
        ent.Comp.Damage.GetDamagePerGroup(ProtoMan, ent.Comp.DamagePerGroup);
        ent.Comp.TotalDamage = ent.Comp.Damage.GetTotal();
        ent.Comp.LastModifiedTime = _timing.CurTime; // Shitmed Change
        Dirty(ent);

        if (damageDelta != null && _appearanceQuery.TryGetComponent(ent, out var appearance))
        {
            _appearance.SetData(
                ent,
                DamageVisualizerKeys.DamageUpdateGroups,
                new DamageVisualizerGroupData(ent.Comp.DamagePerGroup.Keys.ToList()),
                appearance
            );

            if (ent.Comp.Displacement != null)
            {
                _appearance.SetData(
                    ent,
                    DamageVisualizerKeys.Displacement,
                    ent.Comp.Displacement.Value.Id,
                    appearance
                );
            }
            else
            {
                _appearance.RemoveData(ent, DamageVisualizerKeys.Displacement);
            }
        }

        // TODO DAMAGE
        // byref struct event.
        RaiseLocalEvent(ent, new DamageChangedEvent(ent.Comp, damageDelta, interruptsDoAfters, origin, ignoreBlockers, uncappedDamage)); // Shitmed Change, Goob edit
    }

    /// <summary>
    /// Goes through an entity damage's and saves them inside a dictionary if the value is higher than 0
    /// The dictionary is structured with a string for the name of the damage type, and a FixedPoint2 for the numeric damage value
    /// </summary>
    public Dictionary<ProtoId<DamageTypePrototype>, FixedPoint2> GetDamages(Dictionary<ProtoId<DamageGroupPrototype>, FixedPoint2> damagePerGroup, DamageSpecifier damage)
    {
        var damageTypes = new Dictionary<ProtoId<DamageTypePrototype>, FixedPoint2>();

        foreach (var (damageGroupId, _) in damagePerGroup)  //go through each group
        {
            var group = ProtoMan.Index<DamageGroupPrototype>(damageGroupId);  //get group
            foreach (var type in group.DamageTypes) //go through each type inside that group
            {
                if (!damage.DamageDict.TryGetValue(type, out var damageValue) || damageValue == 0) //get value and make sure it isn't 0
                    continue;

                damageTypes.Add(type, damageValue);
            }
        }
        return damageTypes;
    }

    public void CopyComponent(Entity<DamageableComponent?> entity, EntityUid clone)
    {
        if (!Resolve(entity, ref entity.Comp, false))
            return;

        // Don't clone current damage values.
        var cloneComp = EnsureComp<DamageableComponent>(clone);
        cloneComp.Displacement = entity.Comp.Displacement;
        cloneComp.DamageModifierSetId = entity.Comp.DamageModifierSetId;
        cloneComp.RadiationDamageTypeIDs = new (entity.Comp.RadiationDamageTypeIDs);
        Dirty(clone, cloneComp);
    }
}
